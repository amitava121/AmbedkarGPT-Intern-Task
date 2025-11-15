#!/bin/bash
# Test Suite for AmbedkarGPT
# Exit code 0 = all pass, non-zero = failures

set -e

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
PYTHON="$PROJECT_DIR/.venv/bin/python"
MAIN_PY="$PROJECT_DIR/main.py"

# Test counter
TESTS_RUN=0
TESTS_PASSED=0
TESTS_FAILED=0

echo "========================================"
echo "AmbedkarGPT Test Suite"
echo "========================================"
echo ""

# Function to run a test
run_test() {
    local test_name="$1"
    local question="$2"
    local expected_keyword="$3"
    local should_refuse="${4:-false}"
    
    TESTS_RUN=$((TESTS_RUN + 1))
    echo -n "Test $TESTS_RUN: $test_name ... "
    
    # Run the question through the system
    answer=$(printf "%s\nquit\n" "$question" | "$PYTHON" "$MAIN_PY" 2>&1 | grep -A 20 "Ask a question:" | tail -n +2 | head -n 1)
    
    if [ "$should_refuse" = "true" ]; then
        # Test expects refusal message
        if echo "$answer" | grep -q "not found in the document"; then
            echo -e "${GREEN}PASS${NC}"
            TESTS_PASSED=$((TESTS_PASSED + 1))
            return 0
        else
            echo -e "${RED}FAIL${NC}"
            echo "  Expected: Refusal message"
            echo "  Got: $answer"
            TESTS_FAILED=$((TESTS_FAILED + 1))
            return 1
        fi
    else
        # Test expects answer with keyword
        if echo "$answer" | grep -qi "$expected_keyword"; then
            echo -e "${GREEN}PASS${NC}"
            TESTS_PASSED=$((TESTS_PASSED + 1))
            return 0
        else
            echo -e "${RED}FAIL${NC}"
            echo "  Expected keyword: '$expected_keyword'"
            echo "  Got: $answer"
            TESTS_FAILED=$((TESTS_FAILED + 1))
            return 1
        fi
    fi
}

# Check prerequisites
if [ ! -f "$PYTHON" ]; then
    echo -e "${RED}ERROR: Python virtual environment not found at $PYTHON${NC}"
    echo "Run: python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

if [ ! -f "$MAIN_PY" ]; then
    echo -e "${RED}ERROR: main.py not found at $MAIN_PY${NC}"
    exit 1
fi

# Check Ollama is running
if ! command -v ollama &> /dev/null; then
    echo -e "${YELLOW}WARNING: Ollama not found in PATH${NC}"
fi

echo "Running tests..."
echo ""

# Test Category 1: Direct Factual Questions
echo "Category 1: Direct Factual Questions"
run_test "Real remedy question" \
    "What is the real remedy according to the text?" \
    "destroy.*belief.*sanctity.*shastras"

run_test "Real enemy question" \
    "What is the real enemy according to the speech?" \
    "belief.*shastras"

run_test "Caste problem nature" \
    "What is the problem of caste described as?" \
    "overthrowing.*authority.*shastras"

run_test "Social reform comparison" \
    "What comparison is made about the work of social reform?" \
    "gardener.*pruning"

echo ""

# Test Category 2: Causal/Why Questions
echo "Category 2: Causal/Why Questions"
run_test "Why people can't get rid of caste" \
    "Why does the speaker say people cannot get rid of caste?" \
    "believe.*sanctity.*shastras"

run_test "Why destroy belief in shastras" \
    "Why must belief in the shastras be destroyed?" \
    "succeed.*caste"

echo ""

# Test Category 3: Refusal Tests (Out of Scope)
echo "Category 3: Refusal Tests (Out of Scope)"
run_test "Biographical question (should refuse)" \
    "Who was Ambedkar?" \
    "" \
    "true"

run_test "Date question (should refuse)" \
    "When was this speech given?" \
    "" \
    "true"

run_test "Modern context question (should refuse)" \
    "How does this apply to modern India?" \
    "" \
    "true"

echo ""

# Test Category 4: System Functionality
echo "Category 4: System Functionality"
echo -n "Test: Vector store persistence check ... "
if [ -d "$PROJECT_DIR/chroma_db" ]; then
    echo -e "${GREEN}PASS${NC}"
    TESTS_PASSED=$((TESTS_PASSED + 1))
else
    echo -e "${YELLOW}SKIP${NC} (run main.py first)"
fi
TESTS_RUN=$((TESTS_RUN + 1))

echo -n "Test: Speech file exists ... "
if [ -f "$PROJECT_DIR/speech.txt" ]; then
    echo -e "${GREEN}PASS${NC}"
    TESTS_PASSED=$((TESTS_PASSED + 1))
else
    echo -e "${RED}FAIL${NC}"
    TESTS_FAILED=$((TESTS_FAILED + 1))
fi
TESTS_RUN=$((TESTS_RUN + 1))

echo ""
echo "========================================"
echo "Test Results"
echo "========================================"
echo "Total Tests: $TESTS_RUN"
echo -e "Passed: ${GREEN}$TESTS_PASSED${NC}"
echo -e "Failed: ${RED}$TESTS_FAILED${NC}"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All tests passed!${NC}"
    exit 0
else
    echo -e "${RED}✗ Some tests failed${NC}"
    exit 1
fi
