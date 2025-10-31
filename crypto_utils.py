import os
import json
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import base64

class CryptoManager:
    def __init__(self, password=None):
        self.password = password or os.urandom(32)
        self.private_key = None
        self.public_key = None
        self.load_or_generate_keys()
    
    def load_or_generate_keys(self):
        """تحميل أو توليد المفاتيح"""
        try:
            with open('private_key.pem', 'rb') as f:
                self.private_key = serialization.load_pem_private_key(
                    f.read(),
                    password=self.password
                )
            with open('public_key.pem', 'rb') as f:
                self.public_key = serialization.load_pem_public_key(f.read())
        except FileNotFoundError:
            self.generate_key_pair()
    
    def generate_key_pair(self):
        """توليد زوج المفاتيح"""
        self.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        self.public_key = self.private_key.public_key()
        
        # حفظ المفاتيح
        with open('private_key.pem', 'wb') as f:
            f.write(self.private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.BestAvailableEncryption(self.password)
            ))
        
        with open('public_key.pem', 'wb') as f:
            f.write(self.public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            ))
    
    def encrypt_message(self, message, public_key=None):
        """تشفير الرسالة"""
        if isinstance(message, str):
            message = message.encode()
        
        # استخدام المفتاح العام المحدد أو المفتاح الخاص
        key = public_key or self.public_key
        
        encrypted = key.encrypt(
            message,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return base64.b64encode(encrypted).decode()
    
    def decrypt_message(self, encrypted_message):
        """فك تشفير الرسالة"""
        encrypted_data = base64.b64decode(encrypted_message)
        
        decrypted = self.private_key.decrypt(
            encrypted_data,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return decrypted.decode()
    
    def sign_message(self, message):
        """توقيع الرسالة"""
        if isinstance(message, str):
            message = message.encode()
        
        signature = self.private_key.sign(
            message,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return base64.b64encode(signature).decode()
    
    def verify_signature(self, message, signature, public_key):
        """التحقق من التوقيع"""
        if isinstance(message, str):
            message = message.encode()
        
        signature_data = base64.b64decode(signature)
        
        try:
            public_key.verify(
                signature_data,
                message,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except:
            return False

    def encrypt_symmetric(self, message, key):
        """تشفير متماثل"""
        if isinstance(message, str):
            message = message.encode()
        
        iv = os.urandom(16)
        cipher = Cipher(algorithms.AES(key), modes.CFB(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        encrypted = encryptor.update(message) + encryptor.finalize()
        return base64.b64encode(iv + encrypted).decode()
    
    def decrypt_symmetric(self, encrypted_message, key):
        """فك تشفير متماثل"""
        data = base64.b64decode(encrypted_message)
        iv = data[:16]
        encrypted = data[16:]
        
        cipher = Cipher(algorithms.AES(key), modes.CFB(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        decrypted = decryptor.update(encrypted) + decryptor.finalize()
        return decrypted.decode()