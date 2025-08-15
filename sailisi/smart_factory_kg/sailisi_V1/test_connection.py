import socket
import requests
from neo4j import GraphDatabase
import time

def test_network_connectivity(host, port):
    """测试网络连通性"""
    print(f"🔍 测试网络连通性: {host}:{port}")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex((host, port))
        sock.close()
        
        if result == 0:
            print("✅ 网络连通性正常")
            return True
        else:
            print("❌ 网络连通性失败")
            return False
    except Exception as e:
        print(f"❌ 网络测试异常: {e}")
        return False

def test_neo4j_http(host, port=7474):
    """测试Neo4j HTTP接口"""
    print(f"🔍 测试Neo4j HTTP接口: http://{host}:{port}")
    try:
        response = requests.get(f"http://{host}:{port}", timeout=5)
        if response.status_code == 200:
            print("✅ Neo4j HTTP接口正常")
            return True
        else:
            print(f"❌ Neo4j HTTP接口异常，状态码: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Neo4j HTTP接口测试失败: {e}")
        return False

def test_neo4j_bolt(uri, username, password):
    """测试Neo4j Bolt连接"""
    print(f"🔍 测试Neo4j Bolt连接: {uri}")
    try:
        driver = GraphDatabase.driver(uri, auth=(username, password))
        with driver.session() as session:
            result = session.run("RETURN 1 as test")
            record = result.single()
            if record and record["test"] == 1:
                print("✅ Neo4j Bolt连接成功")
                driver.close()
                return True
            else:
                print("❌ Neo4j Bolt连接异常")
                driver.close()
                return False
    except Exception as e:
        print(f"❌ Neo4j Bolt连接失败: {e}")
        return False

def main():
    host = "192.168.200.47"
    bolt_port = 7687
    http_port = 7474
    username = "neo4j"
    password = "idt123456"
    
    print("=" * 50)
    print("🔧 Neo4j连接诊断工具")
    print("=" * 50)
    
    # 1. 测试网络连通性
    network_ok = test_network_connectivity(host, bolt_port)
    
    # 2. 测试HTTP接口
    http_ok = test_neo4j_http(host, http_port)
    
    # 3. 测试Bolt连接
    bolt_ok = test_neo4j_bolt(f"bolt://{host}:{bolt_port}", username, password)
    
    print("\n" + "=" * 50)
    print("📊 诊断结果")
    print("=" * 50)
    
    if network_ok and http_ok and bolt_ok:
        print("🎉 所有测试通过！Neo4j连接正常")
    else:
        print("⚠️  发现问题，请检查以下项目：")
        
        if not network_ok:
            print("1. 检查网络连接和防火墙设置")
            print("2. 确认Neo4j服务是否启动")
            print("3. 验证IP地址和端口是否正确")
        
        if not http_ok:
            print("4. 检查Neo4j HTTP端口(7474)是否开放")
            print("5. 确认Neo4j配置允许HTTP访问")
        
        if not bolt_ok:
            print("6. 检查Neo4j Bolt端口(7687)是否开放")
            print("7. 验证用户名密码是否正确")
            print("8. 检查Neo4j配置文件中的认证设置")

if __name__ == "__main__":
    main()

