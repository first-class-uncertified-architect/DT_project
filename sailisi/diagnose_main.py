# -*- coding: utf-8 -*-
"""
诊断main.py服务的依赖和运行状态
"""
import sys
import os

def check_dependencies():
    """检查必要的依赖包"""
    print("🔍 检查Python依赖包...")
    
    required_packages = [
        'flask',
        'flask_cors', 
        'langchain_openai',
        'langchain_core',
        'langchain',
        'neo4j',
        'torch',
        'transformers',
        'sentence_transformers'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package} - 已安装")
        except ImportError:
            print(f"❌ {package} - 未安装")
            missing_packages.append(package)
    
    return missing_packages

def check_files():
    """检查必要的文件和目录"""
    print("\n🔍 检查必要的文件和目录...")
    
    required_items = [
        ('doc_similarity.py', '文件'),
        ('csv_ag.py', '文件'),
        ('data_preprocess.py', '文件'),
        ('smart_factory_kg/sailisi_V1/agent.py', '文件'),
        ('切片', '目录'),
        ('QR台账.csv', '文件'),
        ('供应商质量问题台账.csv', '文件')
    ]
    
    missing_items = []
    
    for item, item_type in required_items:
        if item_type == '文件':
            if os.path.isfile(item):
                print(f"✅ {item} - 文件存在")
            else:
                print(f"❌ {item} - 文件不存在")
                missing_items.append(item)
        else:  # 目录
            if os.path.isdir(item):
                print(f"✅ {item} - 目录存在")
            else:
                print(f"❌ {item} - 目录不存在")
                missing_items.append(item)
    
    return missing_items

def test_imports():
    """测试关键模块的导入"""
    print("\n🔍 测试关键模块导入...")
    
    test_modules = [
        ('doc_similarity', 'doc_initialization, load_docs_from_directory, extract_context_snippet'),
        ('langchain_openai', 'ChatOpenAI'),
        ('langchain_core.prompts', 'ChatPromptTemplate'),
        ('csv_ag', 'csv_main'),
        ('smart_factory_kg.sailisi_V1.agent', 'agent_main'),
        ('data_preprocess', 'data_preprocessing'),
        ('flask', 'Flask'),
        ('flask_cors', 'CORS')
    ]
    
    import_errors = []
    
    for module_name, items in test_modules:
        try:
            exec(f"from {module_name} import {items}")
            print(f"✅ from {module_name} import {items}")
        except Exception as e:
            print(f"❌ from {module_name} import {items} - 错误: {str(e)}")
            import_errors.append((module_name, str(e)))
    
    return import_errors

def check_neo4j_connection():
    """检查Neo4j连接"""
    print("\n🔍 检查Neo4j数据库连接...")
    
    try:
        from neo4j import GraphDatabase
        
        NEO4J_URI = "bolt://192.168.200.47:7687"
        NEO4J_USER = "neo4j"
        NEO4J_PASS = "idt123456"
        
        driver = GraphDatabase.driver(
            NEO4J_URI,
            auth=(NEO4J_USER, NEO4J_PASS),
            encrypted=False,
            connection_timeout=5
        )
        
        driver.verify_connectivity()
        print("✅ Neo4j数据库连接正常")
        driver.close()
        return True
        
    except Exception as e:
        print(f"❌ Neo4j数据库连接失败: {str(e)}")
        return False

def check_vector_db():
    """检查向量数据库初始化"""
    print("\n🔍 检查向量数据库和文档处理...")
    
    try:
        # 检查切片目录
        slice_dir = "切片"
        if not os.path.exists(slice_dir):
            print(f"❌ 切片目录不存在: {slice_dir}")
            return False
        
        # 检查切片目录中的文件
        files = os.listdir(slice_dir)
        if not files:
            print(f"❌ 切片目录为空: {slice_dir}")
            return False
        
        print(f"✅ 切片目录存在，包含 {len(files)} 个文件")
        
        # 尝试导入向量数据库相关模块
        from doc_similarity import load_docs_from_directory, doc_initialization
        print("✅ 向量数据库模块导入成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 向量数据库检查失败: {str(e)}")
        return False

def main():
    """主诊断函数"""
    print("🩺 开始诊断main.py服务...")
    print("=" * 50)
    
    # 检查当前工作目录
    print(f"📂 当前工作目录: {os.getcwd()}")
    print(f"🐍 Python版本: {sys.version}")
    print("=" * 50)
    
    # 检查依赖包
    missing_packages = check_dependencies()
    
    # 检查文件
    missing_files = check_files()
    
    # 测试导入
    import_errors = test_imports()
    
    # 检查Neo4j连接
    neo4j_ok = check_neo4j_connection()
    
    # 检查向量数据库
    vector_db_ok = check_vector_db()
    
    # 总结报告
    print("\n" + "=" * 50)
    print("📋 诊断报告总结:")
    print("=" * 50)
    
    if missing_packages:
        print("❌ 缺少依赖包:")
        for pkg in missing_packages:
            print(f"   - {pkg}")
        print("\n💡 解决方案:")
        print("   pip install " + " ".join(missing_packages))
    else:
        print("✅ 所有依赖包已安装")
    
    if missing_files:
        print("\n❌ 缺少必要文件:")
        for file in missing_files:
            print(f"   - {file}")
    else:
        print("✅ 所有必要文件存在")
    
    if import_errors:
        print("\n❌ 模块导入错误:")
        for module, error in import_errors:
            print(f"   - {module}: {error}")
    else:
        print("✅ 所有模块导入正常")
    
    if neo4j_ok:
        print("✅ Neo4j数据库连接正常")
    else:
        print("❌ Neo4j数据库连接失败")
    
    if vector_db_ok:
        print("✅ 向量数据库检查通过")
    else:
        print("❌ 向量数据库检查失败")
    
    # 给出启动建议
    print("\n" + "=" * 50)
    print("🚀 启动建议:")
    print("=" * 50)
    
    if not missing_packages and not missing_files and not import_errors:
        print("✅ 系统检查通过，可以启动main.py服务")
        print("💡 运行命令: python main.py")
    else:
        print("❌ 请先解决上述问题后再启动服务")
        
        if missing_packages:
            print(f"\n1. 安装缺少的包: pip install {' '.join(missing_packages)}")
        
        if 'torch' in missing_packages or 'transformers' in missing_packages:
            print("2. 对于torch和transformers，建议使用:")
            print("   pip install torch torchvision torchaudio")
            print("   pip install transformers sentence-transformers")
        
        if missing_files:
            print("3. 确保所有必要文件存在于正确位置")
        
        if not neo4j_ok:
            print("4. 检查Neo4j数据库是否运行在 bolt://192.168.200.47:7687")
            print("   用户名: neo4j, 密码: idt123456")

if __name__ == "__main__":
    main()









