import base64
import io
import sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from base64 import urlsafe_b64encode, urlsafe_b64decode
import os

class Symmetric:
    password = "dGl0YW5AODEw"
    iv = "eQ48Z2TCvFzzanQ4Puc9sg=="
    salt = "5XfQJSGqIwqHMjslqT5_bg=="
    @staticmethod
    def symmetric_encrypt(data):
        encoded_data = base64.b64encode(data.encode('utf-8'))
        return encoded_data.decode('utf-8')

    @staticmethod
    def symmetric_decrypt(data):
        decode_data = base64.b64decode(data.encode('utf-8'))
        return decode_data.decode('utf-8')

    def encrypt_message(self, data):
        # 使用PBKDF2从密码派生密钥
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=urlsafe_b64decode(self.salt),
            iterations=100000,
        )
        key = kdf.derive(self.password.encode())

        # 初始化向量IV
        cipher = Cipher(algorithms.AES(key), modes.CFB(urlsafe_b64decode(self.iv)), backend=default_backend())
        encryptor = cipher.encryptor()

        # 对数据进行填充以符合AES块大小要求
        padder = padding.PKCS7(algorithms.AES.block_size).padder()
        padded_data = padder.update(data.encode()) + padder.finalize()

        # 加密数据
        ciphertext = encryptor.update(padded_data) + encryptor.finalize()

        # 返回加密数据和初始化向量（IV）和盐（salt）
        return urlsafe_b64encode(ciphertext).decode('utf-8')


    def decrypt_message(self, ciphertext_b64):
        # 解码IV、盐和密文
        iv = urlsafe_b64decode(self.iv)
        salt = urlsafe_b64decode(self.salt)
        ciphertext = urlsafe_b64decode(ciphertext_b64)

        # 使用PBKDF2从密码派生密钥
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = kdf.derive(self.password.encode())

        # 解密数据
        cipher = Cipher(algorithms.AES(key), modes.CFB(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        decrypted_padded_data = decryptor.update(ciphertext) + decryptor.finalize()

        # 去除填充以得到原始数据
        unpadder = padding.PKCS7(algorithms.AES.block_size).unpadder()
        decrypted_data = unpadder.update(decrypted_padded_data) + unpadder.finalize()
        return decrypted_data.decode('utf-8')


class SensutiveInfo:
    def __enter__(self):
        self._original_stdout = sys.stdout
        self.buffer = io.StringIO()
        sys.stdout = self.buffer

    def __exit__(self, exc_type, exc_val, exc_tb):
        sys.stdout = self._original_stdout
        self.buffer.close()


if __name__ == '__main__':
    log_info = Symmetric().symmetric_encrypt("titan@810")
    print(log_info)
    print(Symmetric().symmetric_decrypt(log_info))
    with SensutiveInfo():
        print(Symmetric().symmetric_decrypt(log_info))

    password = "titan@810"
    ciphertext = Symmetric().encrypt_message(password)
    print("Encrypted:", ciphertext)  # 查看加密后的信息，通常用于存储或传输
    print("Decrypted:", Symmetric().decrypt_message(ciphertext))  # 解密信息并打印出来以验证结果是否正确
