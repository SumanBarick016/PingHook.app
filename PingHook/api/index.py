from flask import Flask, request, jsonify

app = Flask(__name__)

# Note: Vercel serverless functions are stateless. 
# Global variables will not persist reliably between different invocations/instances.
# For production, use a database (e.g., Vercel KV, MongoDB, Postgres).
latest_data = {}

@app.route('/api/data', methods=['GET', 'POST'])
def handle_data():
    global latest_data
    
    if request.method == 'POST':
        try:
            data = request.json
            if not data:
                return jsonify({"error": "No JSON data provided"}), 400
            
            latest_data = data
            print(f"Received data: {data}")
            return jsonify({"status": "success", "received": data}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500
            
    elif request.method == 'GET':
        if not latest_data:
            return jsonify({"status": "empty", "message": "No data received yet"}), 200
        return jsonify(latest_data), 200

# This is required for Vercel to find the app
if __name__ == '__main__':
    app.run(debug=True)
