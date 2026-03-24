#!/usr/bin/env bash
# Text Agent - Integration Test Script
# Run comprehensive tests against the API

set -e

BASE_URL="${BASE_URL:-http://localhost:5000}"
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo "======================================"
echo "🧪 Text Agent Integration Tests"
echo "======================================"
echo "Target: $BASE_URL"
echo ""

# Test counter
PASSED=0
FAILED=0

# Test function
test_endpoint() {
    local name="$1"
    local method="$2"
    local endpoint="$3"
    local expected="$4"
    local data="$5"
    
    echo -n "Testing $name... "
    
    if [ "$method" == "GET" ]; then
        response=$(curl -s -w "\n%{http_code}" "$BASE_URL$endpoint")
    elif [ "$method" == "POST" ]; then
        response=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL$endpoint" \
            -H "Content-Type: application/json" \
            -d "$data")
    fi
    
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n -1)
    
    if [ "$http_code" == "$expected" ]; then
        echo -e "${GREEN}✓ PASSED${NC}"
        ((PASSED++))
    else
        echo -e "${RED}✗ FAILED${NC} (Expected $expected, got $http_code)"
        echo "Response: $body"
        ((FAILED++))
    fi
}

# Check if server is running
echo "Checking server availability..."
if ! curl -s "$BASE_URL/health" > /dev/null 2>&1; then
    echo -e "${RED}Server not available at $BASE_URL${NC}"
    echo "Start the server with: python server_agent.py"
    exit 1
fi
echo -e "${GREEN}Server is running!${NC}"
echo ""

# Run tests
echo "Running API tests..."
echo ""

test_endpoint "Health Check" "GET" "/health" "200"
test_endpoint "Index Page" "GET" "/" "200"
test_endpoint "Help Endpoint" "GET" "/api/help" "200"
test_endpoint "Time Command (GET)" "GET" "/api/command/time" "200"
test_endpoint "Time Command (POST)" "POST" "/api/command" "200" '{"command": "what time is it"}'
test_endpoint "Date Command" "POST" "/api/command" "200" '{"command": "what is the date"}'
test_endpoint "Hello Command" "POST" "/api/command" "200" '{"command": "hello"}'
test_endpoint "Help Command" "POST" "/api/command" "200" '{"command": "help"}'
test_endpoint "Search Command" "POST" "/api/command" "200" '{"command": "search for tests"}'
test_endpoint "Open Google" "POST" "/api/command" "200" '{"command": "open google"}'
test_endpoint "Status Command" "POST" "/api/command" "200" '{"command": "status"}'
test_endpoint "Unknown Command" "POST" "/api/command" "200" '{"command": "xyzabc"}'
test_endpoint "Empty Command" "POST" "/api/command" "400" '{}'
test_endpoint "Invalid JSON" "POST" "/api/command" "400" 'not json'

echo ""
echo "======================================"
echo "📊 Test Results"
echo "======================================"
echo -e "Passed: ${GREEN}$PASSED${NC}"
echo -e "Failed: ${RED}$FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ All tests passed!${NC}"
    exit 0
else
    echo -e "${RED}❌ Some tests failed!${NC}"
    exit 1
fi
