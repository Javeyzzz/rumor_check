import os
import json
from pathlib import Path
from langchain.document_loaders import TextLoader, DirectoryLoader
from langchain.text_splitter import CharacterTextSplitter
from langchain.vectorstores import FAISS
from langchain.embeddings import HuggingFaceEmbeddings

class KnowledgeBaseBuilder:
    def __init__(self, knowledge_dir=None, vector_db_dir=None):
        self.knowledge_dir = knowledge_dir or Path(__file__).parent
        self.vector_db_dir = vector_db_dir or Path(__file__).parent.parent / "data" / "vector_db"
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        os.makedirs(self.vector_db_dir, exist_ok=True)

    def _load_sample_data(self):
        sample_data = [
            {
                "title": "辟谣：新冠疫苗导致不孕不育",
                "content": "经权威机构证实，新冠疫苗不会导致不孕不育。世界卫生组织、中国疾控中心等多个权威机构均明确表示，目前没有任何科学证据表明新冠疫苗会影响生育能力。接种疫苗是安全有效的防护措施。"
            },
            {
                "title": "辟谣：食用碘盐可以防辐射",
                "content": "食用碘盐无法预防核辐射。专家指出，碘盐中的碘含量极低，远不足以起到防辐射作用。预防核辐射需要服用专门的碘片，并且必须在专业指导下进行。"
            },
            {
                "title": "辟谣：5G信号传播新冠病毒",
                "content": "5G信号不会传播新冠病毒。病毒传播需要生物载体，而5G信号是电磁波，两者没有任何关联。世界卫生组织和多个权威机构已多次澄清此谣言。"
            },
            {
                "title": "辟谣：转基因食品致癌",
                "content": "转基因食品经过严格的安全评估，目前没有科学证据表明转基因食品会致癌。中国、美国、欧盟等多个国家和地区的权威机构均认可转基因食品的安全性。"
            },
            {
                "title": "辟谣：接种疫苗会改变人体DNA",
                "content": "疫苗不会改变人体DNA。疫苗的作用是刺激免疫系统产生抗体，不会进入细胞核，也不会改变人体的遗传物质。这是经过科学验证的事实。"
            },
            {
                "title": "辟谣：手机基站辐射危害健康",
                "content": "手机基站辐射符合国际安全标准，不会对人体健康造成危害。世界卫生组织等权威机构的研究表明，基站辐射水平远低于国际非电离辐射防护委员会制定的安全限值。"
            },
            {
                "title": "辟谣：隔夜菜致癌",
                "content": "隔夜菜不一定致癌。只要储存得当（如冷藏），隔夜菜是安全的。致癌说法主要源于亚硝酸盐，但实验证明，隔夜菜中的亚硝酸盐含量远低于国家标准限值。"
            },
            {
                "title": "辟谣：菠菜和豆腐不能一起吃",
                "content": "菠菜和豆腐可以一起吃。虽然菠菜中含有草酸，会与豆腐中的钙结合形成草酸钙，但这并不会影响人体对钙的吸收，且草酸钙也不会在体内形成结石。"
            },
            {
                "title": "辟谣：微波炉加热食物致癌",
                "content": "微波炉加热食物不会致癌。微波炉使用的是微波辐射，这种辐射不会使食物产生放射性。世界卫生组织明确表示，正确使用微波炉是安全的。"
            },
            {
                "title": "辟谣：维生素C可以治疗感冒",
                "content": "维生素C不能治疗感冒。虽然维生素C对免疫系统有一定益处，但目前没有科学证据表明它可以治疗或预防感冒。感冒是自限性疾病，通常一周左右会自行痊愈。"
            }
        ]
        
        data_file = self.knowledge_dir / "rumor_data.json"
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(sample_data, f, ensure_ascii=False, indent=2)
        
        for i, item in enumerate(sample_data):
            txt_file = self.knowledge_dir / f"rumor_{i+1}.txt"
            with open(txt_file, 'w', encoding='utf-8') as f:
                f.write(f"标题：{item['title']}\n\n内容：{item['content']}")
        
        return sample_data

    def build(self):
        try:
            if not any(os.listdir(self.knowledge_dir)):
                self._load_sample_data()
            
            loader = DirectoryLoader(str(self.knowledge_dir), glob="*.txt", loader_cls=TextLoader)
            documents = loader.load()
            
            text_splitter = CharacterTextSplitter(
                separator="\n",
                chunk_size=500,
                chunk_overlap=50,
                length_function=len
            )
            texts = text_splitter.split_documents(documents)
            
            vector_db = FAISS.from_documents(texts, self.embeddings)
            vector_db.save_local(str(self.vector_db_dir))
            
            print(f"知识库构建完成！共处理 {len(texts)} 个文本片段")
            return True
        except Exception as e:
            print(f"知识库构建失败: {str(e)}")
            return False

if __name__ == "__main__":
    builder = KnowledgeBaseBuilder()
    builder.build()