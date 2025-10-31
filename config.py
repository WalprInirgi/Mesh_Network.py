# إعدادات التكوين
CONFIG = {
    'default_port': 8888,
    'broadcast_port': 8889,
    'max_hops': 10,
    'heartbeat_interval': 30,  # ثانية
    'discovery_interval': 60,  # ثانية
    'socket_timeout': 5,  # ثانية
    'max_packet_size': 1024,
    'encryption_enabled': True,
    'log_level': 'INFO'  # DEBUG, INFO, WARNING, ERROR
}

# إعدادات السيرفر عبر الإنترنت
INTERNET_CONFIG = {
    'discovery_server': 'http://your-discovery-server.com',
    'registration_interval': 300,  # ثانية
    'public_ip_service': 'https://api.ipify.org'
}