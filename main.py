import argparse
import sys
from node import MeshNode

def main():
    parser = argparse.ArgumentParser(description='Mesh Network Node')
    parser.add_argument('--node-id', required=True, help='Unique node identifier')
    parser.add_argument('--port', type=int, default=8888, help='Port to listen on')
    parser.add_argument('--host', default='0.0.0.0', help='Host to bind to')
    parser.add_argument('--internet', action='store_true', help='Enable internet mode')
    
    args = parser.parse_args()
    
    print("🌐 Starting Mesh Network Node...")
    print(f"   Node ID: {args.node_id}")
    print(f"   Port: {args.port}")
    print(f"   Internet Mode: {args.internet}")
    print("   Encryption: Enabled (RSA-2048)")
    
    try:
        node = MeshNode(
            node_id=args.node_id,
            use_internet=args.internet,
            host=args.host,
            port=args.port
        )
        
        node.start()
        
        print("\n✅ Node started successfully!")
        print("   Press Ctrl+C to stop")
        
        # الانتظار حتى الإنهاء
        while node.running:
            import time
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Shutting down node...")
        node.stop()
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()