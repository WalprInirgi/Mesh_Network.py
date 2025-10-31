import socket
import threading
import json
import time
import select
from datetime import datetime
import requests

class NetworkManager:
    def __init__(self, node_id, host='0.0.0.0', port=8888, use_internet=False):
        self.node_id = node_id
        self.host = host
        self.port = port
        self.use_internet = use_internet
        self.nodes = {}  # {node_id: (ip, port, public_key)}
        self.message_queue = []
        self.running = False
        self.socket = None
        self.message_handlers = []
        
        # للاتصال عبر الإنترنت
        self.discovery_server = "http://your-discovery-server.com"  # ضع رابط السيرفر الخاص بك
        
    def start(self):
        """بدء الخادم"""
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket.bind((self.host, self.port))
        
        self.running = True
        
        # بدء ثريد الاستقبال
        receive_thread = threading.Thread(target=self._receive_loop)
        receive_thread.daemon = True
        receive_thread.start()
        
        # بدء ثريد المعالجة
        process_thread = threading.Thread(target=self._process_loop)
        process_thread.daemon = True
        process_thread.start()
        
        # التسجيل في الشبكة
        if self.use_internet:
            self._register_with_discovery_server()
        else:
            self._broadcast_presence()
        
        print(f"Node {self.node_id} started on {self.host}:{self.port}")
    
    def stop(self):
        """إيقاف الخادم"""
        self.running = False
        if self.socket:
            self.socket.close()
    
    def _receive_loop(self):
        """حلقة استقبال الرسائل"""
        while self.running:
            try:
                ready = select.select([self.socket], [], [], 1)
                if ready[0]:
                    data, addr = self.socket.recvfrom(1024)
                    message = json.loads(data.decode())
                    self.message_queue.append((message, addr))
            except Exception as e:
                if self.running:
                    print(f"Receive error: {e}")
    
    def _process_loop(self):
        """حلقة معالجة الرسائل"""
        while self.running:
            if self.message_queue:
                message, addr = self.message_queue.pop(0)
                self._handle_message(message, addr)
            time.sleep(0.1)
    
    def _handle_message(self, message, addr):
        """معالجة الرسالة المستلمة"""
        msg_type = message.get('type')
        
        if msg_type == 'discovery':
            self._handle_discovery(message, addr)
        elif msg_type == 'message':
            self._handle_regular_message(message, addr)
        elif msg_type == 'routing':
            self._handle_routing_message(message, addr)
        
        # إشعار المعالجات
        for handler in self.message_handlers:
            handler(message, addr)
    
    def _handle_discovery(self, message, addr):
        """معالجة رسائل الاكتشاف"""
        node_id = message['node_id']
        public_key_pem = message['public_key']
        
        # إضافة العقدة إلى الشبكة
        self.nodes[node_id] = (addr[0], message['port'], public_key_pem)
        print(f"Discovered node: {node_id} at {addr[0]}:{message['port']}")
    
    def _handle_regular_message(self, message, addr):
        """معالجة الرسائل العادية"""
        if message['destination'] == self.node_id:
            print(f"Message from {message['source']}: {message['content']}")
        else:
            # توجيه الرسالة إذا لم تكن لنا
            self._route_message(message)
    
    def _handle_routing_message(self, message, addr):
        """معالجة رسائل التوجيه"""
        # تحديث جدول التوجيه
        pass
    
    def _broadcast_presence(self):
        """البث لتعريف العقدة بالشبكة"""
        discovery_msg = {
            'type': 'discovery',
            'node_id': self.node_id,
            'port': self.port,
            'public_key': 'temp_key',  # سيتم استبداله بالمفتاح الفعلي
            'timestamp': datetime.now().isoformat()
        }
        
        self._broadcast(discovery_msg)
    
    def _register_with_discovery_server(self):
        """التسجيل في سيرفر الاكتشاف عبر الإنترنت"""
        try:
            data = {
                'node_id': self.node_id,
                'ip': self._get_public_ip(),
                'port': self.port,
                'public_key': 'temp_key'
            }
            response = requests.post(f"{self.discovery_server}/register", json=data)
            if response.status_code == 200:
                nodes = response.json().get('nodes', [])
                for node in nodes:
                    self.nodes[node['node_id']] = (node['ip'], node['port'], node['public_key'])
        except Exception as e:
            print(f"Discovery server registration failed: {e}")
    
    def _get_public_ip(self):
        """الحصول على IP العام"""
        try:
            return requests.get('https://api.ipify.org').text
        except:
            return "unknown"
    
    def send_message(self, destination_id, content, max_hops=5):
        """إرسال رسالة إلى عقدة محددة"""
        message = {
            'type': 'message',
            'source': self.node_id,
            'destination': destination_id,
            'content': content,
            'timestamp': datetime.now().isoformat(),
            'message_id': f"{self.node_id}_{int(time.time())}",
            'hops': 0,
            'max_hops': max_hops,
            'path': [self.node_id]
        }
        
        if destination_id in self.nodes:
            # إرسال مباشر إذا العقدة معروفة
            node_info = self.nodes[destination_id]
            self._send_to_node(message, node_info)
        else:
            # البث للعثور على المسار
            self._broadcast(message)
    
    def _route_message(self, message):
        """توجيه الرسالة عبر الشبكة"""
        if message['hops'] >= message['max_hops']:
            return  # تجاوز الحد الأقصى للقفزات
        
        message['hops'] += 1
        message['path'].append(self.node_id)
        
        destination = message['destination']
        
        if destination in self.nodes:
            # إرسال إلى الوجهة إذا معروفة
            self._send_to_node(message, self.nodes[destination])
        else:
            # البث للعثور على المسار
            self._broadcast(message)
    
    def _send_to_node(self, message, node_info):
        """إرسال رسالة إلى عقدة محددة"""
        try:
            ip, port, _ = node_info
            data = json.dumps(message).encode()
            self.socket.sendto(data, (ip, port))
        except Exception as e:
            print(f"Send error: {e}")
    
    def _broadcast(self, message):
        """بث رسالة لجميع العقد المعروفة"""
        for node_id, node_info in self.nodes.items():
            if node_id != self.node_id:  # لا ترسل لنفسك
                self._send_to_node(message, node_info)
    
    def add_message_handler(self, handler):
        """إضافة معالج للرسائل"""
        self.message_handlers.append(handler)
    
    def get_network_nodes(self):
        """الحصول على قائمة العقد في الشبكة"""
        return list(self.nodes.keys())