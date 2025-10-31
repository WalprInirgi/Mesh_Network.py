import threading
import time
from network_manager import NetworkManager
from crypto_utils import CryptoManager

class MeshNode:
    def __init__(self, node_id, use_internet=False, host='0.0.0.0', port=8888):
        self.node_id = node_id
        self.crypto = CryptoManager()
        self.network = NetworkManager(node_id, host, port, use_internet)
        self.running = False
        
        # إضافة معالج الرسائل
        self.network.add_message_handler(self.handle_incoming_message)
    
    def start(self):
        """بدء العقدة"""
        self.running = True
        self.network.start()
        
        # بدء واجهة المستخدم
        ui_thread = threading.Thread(target=self._user_interface)
        ui_thread.daemon = True
        ui_thread.start()
    
    def stop(self):
        """إيقاف العقدة"""
        self.running = False
        self.network.stop()
    
    def handle_incoming_message(self, message, addr):
        """معالجة الرسائل الواردة"""
        if message.get('type') == 'message' and message.get('destination') == self.node_id:
            print(f"\n📨 New message from {message['source']}:")
            print(f"   Content: {message['content']}")
            print(f"   Path: {' -> '.join(message['path'])}")
            print(f"   Hops: {message['hops']}")
    
    def send_message(self, destination_id, message_content):
        """إرسال رسالة مشفرة"""
        # تشفير الرسالة (في الواقع العملي، ستستخدم المفتاح العام للمستلم)
        encrypted_content = self.crypto.encrypt_message(message_content)
        
        # إرسال الرسالة
        self.network.send_message(destination_id, encrypted_content)
        print(f"Message sent to {destination_id}")
    
    def _user_interface(self):
        """واجهة المستخدم البسيطة"""
        time.sleep(1)  # انتظار بدء الشبكة
        
        while self.running:
            print("\n" + "="*50)
            print("Mesh Network Node - Control Panel")
            print("="*50)
            print("1. Send message")
            print("2. List network nodes")
            print("3. Node status")
            print("4. Exit")
            
            try:
                choice = input("\nSelect option (1-4): ").strip()
                
                if choice == '1':
                    self._send_message_ui()
                elif choice == '2':
                    self._list_nodes_ui()
                elif choice == '3':
                    self._node_status_ui()
                elif choice == '4':
                    self.stop()
                    break
                else:
                    print("Invalid option")
            except KeyboardInterrupt:
                self.stop()
                break
            except Exception as e:
                print(f"Error: {e}")
    
    def _send_message_ui(self):
        """واجهة إرسال الرسالة"""
        destination = input("Enter destination node ID: ").strip()
        message = input("Enter your message: ").strip()
        
        if destination and message:
            self.send_message(destination, message)
        else:
            print("Destination and message are required!")
    
    def _list_nodes_ui(self):
        """عرض قائمة العقد"""
        nodes = self.network.get_network_nodes()
        print(f"\n📋 Network Nodes ({len(nodes)} nodes):")
        for node in nodes:
            print(f"   • {node}")
    
    def _node_status_ui(self):
        """عرض حالة العقدة"""
        print(f"\n📊 Node Status:")
        print(f"   Node ID: {self.node_id}")
        print(f"   Port: {self.network.port}")
        print(f"   Internet Mode: {'Enabled' if self.network.use_internet else 'Local Only'}")
        print(f"   Network Nodes: {len(self.network.nodes)}")