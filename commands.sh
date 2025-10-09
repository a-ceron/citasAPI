
#!/bin/bash

mkdir -p /workspaces/python/src/instance
chmod 755 /workspaces/python/src/instance

flask db migrate -m "Initial migration"
flask db upgrade


ACCESS_TOKEN=$(curl -s -X POST http://127.0.0.1:5000/login \
    -H 'Content-Type: application/json' \
    -d '{"email":"admin@example.com","password":"MiPassword123"}' | jq -r '.access_token')