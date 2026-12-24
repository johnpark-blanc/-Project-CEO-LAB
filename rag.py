import json
import re
import threading
from functools import lru_cache

from search_flow import build_search_graph
from pathlib import Path

from langchain_core.tools import tool
from kiwipiepy import Kiwi
from langchain_chroma import Chroma
from langchain_community.cross_encoders import HuggingFaceCrossEncoder
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.retrievers import BM25Retriever
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

DOCUMENTS = Path(__file__).resolve().parent / "documents"
EMBEDDING_MODEL = "text-embedding-3-small"
RERANK_MODEL = "BAAI/bge-reranker-v2-m3"
SKIP_PAGES = {"market_guide.pdf": {28, 29}}  # 출처 목록 쪽은 검색 대상에서 뺀다.
REPEATED_LINE = "AI Agent V2 실습용 가상 자료"
PAGE_MARK = re.compile(r"\d+ / \d+")
EXPECTED_CHUNKS = 42  # 예산 15쪽 + 시장 27쪽
KEYWORD_TAGS = ("N", "VV", "VA", "MM", "XR", "SN", "SL", "SH")  # 명사·용언 어간·관형사·숫자·외국어
CANDIDATES = 12  # 검색기마다 리랭커에 넘기는 후보 수
RRF_K = 60  # 역순위 점수 1 / (60 + 순위)의 상수


def load_chunks(directory=DOCUMENTS):
    """PDF 페이지를 청크로 나누고 출처·페이지·청크 ID를 붙인다."""
    # TODO(Q1): PDF를 페이지별로 읽고 청크를 나눈 뒤 source, page, chunk_id를 채운다.
    chunks = []
    for path in sorted(Path(directory).glob("*.pdf")):
        for doc in PyPDFLoader(str(path)).load():  # 한 쪽이 한 청크다.
            page = doc.metadata["page"] + 1  # 로더는 0부터 세므로 1부터로 바꾼다.
            if page in SKIP_PAGES.get(path.name, ()):
                continue
            lines = doc.page_content.splitlines()
            # 쪽마다 반복되는 문서 이름, 안내 줄, "1 / 15" 쪽 번호를 지우고 쪽 제목부터 남긴다.
            if len(lines) > 3 and lines[1].strip() == REPEATED_LINE and PAGE_MARK.fullmatch(lines[2].strip()):
                lines = lines[3:]
            doc.page_content = "\n".join(lines).strip()
            doc.metadata = {"source": path.name, "page": page, "chunk_id": f"{path.stem}-{page}"}
            chunks.append(doc)
    if directory == DOCUMENTS and len(chunks) != EXPECTED_CHUNKS:
        raise ValueError(f"청크는 {EXPECTED_CHUNKS}개여야 하는데 {len(chunks)}개입니다.")
    return chunks


@lru_cache(maxsize=1)
def load_kiwi():
    return Kiwi()


def tokenize(text):
    """키워드 검색용으로 조사·어미를 버리고 뜻이 있는 형태소만 남긴다."""
    return [token.form.lower() for token in load_kiwi().tokenize(text) if token.tag.startswith(KEYWORD_TAGS)]


def build_index(directory=DOCUMENTS, embeddings=None):
    chunks = load_chunks(directory)
    ids = [doc.metadata["chunk_id"] for doc in chunks]
    vector = Chroma.from_documents(
        chunks, embedding=embeddings if embeddings is not None else OpenAIEmbeddings(model=EMBEDDING_MODEL),
        ids=ids, collection_name="course_v2",
    )
    keyword = BM25Retriever.from_documents(chunks, k=min(CANDIDATES, len(chunks)), preprocess_func=tokenize)
    return vector.as_retriever(search_kwargs={"k": min(CANDIDATES, len(chunks))}), keyword


def hybrid_search(query, vector, keyword):
    """두 순위를 역순위 점수로 합치고 청크 ID 기준 중복을 제거한다."""
    # TODO(Q2): 두 검색기의 결과를 청크 ID로 합치고 순위 점수가 높은 후보를 정렬한다.
    scores, chunks = {}, {}
    for retriever in (vector, keyword):
        for rank, doc in enumerate(retriever.invoke(query), start=1):
            chunk_id = doc.metadata["chunk_id"]
            chunks[chunk_id] = doc  # 같은 ID는 하나만 남는다.
            scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (RRF_K + rank)
    return [chunks[chunk_id] for chunk_id in sorted(scores, key=scores.get, reverse=True)]


def rerank(query, candidates, ranker, limit=3):
    """Cross-Encoder 점수로 재정렬하고 근거와 출처를 반환한다."""
    # TODO(Q3): 질문·청크 쌍을 점수화하고 text, source, page가 담긴 상위 근거를 반환한다.
    if not candidates:
        return []
    scores = ranker.score([(query, doc.page_content) for doc in candidates])
    ranked = sorted(zip(scores, candidates), key=lambda pair: pair[0], reverse=True)
    return [{"text": doc.page_content, "source": doc.metadata["source"], "page": doc.metadata["page"]}
            for _, doc in ranked[:limit]]



def build_search_tool(review, directory=DOCUMENTS):
    @tool
    def search_documents(query: str) -> str:
        """프로젝트 PDF에서 정책, 규정, 공략 등의 근거와 페이지를 검색한다.

        검색어 하나에는 한 가지 주제만 담는다. 서로 다른 항목을 함께 물으면 항목마다 따로 호출한다.
        """
        nonlocal index, ranker
        with lock:  # 병렬 첫 검색이 인덱스를 동시에 만들지 않도록 한다.
            if index is None:
                index = build_index(directory)
            if ranker is None:
                ranker = HuggingFaceCrossEncoder(
                    model_name=RERANK_MODEL, model_kwargs={"device": "cpu"}
                )
        vector, keyword = index

        def retrieve(question):
            return rerank(question, hybrid_search(question, vector, keyword), ranker)

        # TODO(Q4): build_search_graph(retrieve, review)를 만들고 invoke 결과의 result를 JSON으로 반환한다.
        # 입력 상태는 original=query, query=query, rewrites=0이다.
        state = build_search_graph(retrieve, review).invoke(
            {"original": query, "query": query, "rewrites": 0}
        )
        return json.dumps(state["result"], ensure_ascii=False)

    index = ranker = None
    lock = threading.Lock()
    return search_documents
