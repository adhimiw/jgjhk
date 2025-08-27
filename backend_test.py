import requests
import sys
import json
from datetime import datetime

class QuizPlatformAPITester:
    def __init__(self, base_url="https://speedquiz-1.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.expected_categories = ["General Knowledge", "Science", "Programming", "Sports"]

    def run_test(self, name, method, endpoint, expected_status, data=None, expected_data_checks=None):
        """Run a single API test with optional data validation"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)

            print(f"   Status Code: {response.status_code}")
            
            # Check status code
            status_ok = response.status_code == expected_status
            if not status_ok:
                print(f"❌ Failed - Expected status {expected_status}, got {response.status_code}")
                if response.text:
                    print(f"   Response: {response.text[:200]}...")
                return False, {}

            # Try to parse JSON response
            try:
                response_data = response.json()
                print(f"   Response received: {len(str(response_data))} characters")
            except:
                print(f"❌ Failed - Invalid JSON response")
                return False, {}

            # Run additional data checks if provided
            if expected_data_checks:
                for check_name, check_func in expected_data_checks.items():
                    if not check_func(response_data):
                        print(f"❌ Failed - Data validation '{check_name}' failed")
                        return False, response_data

            self.tests_passed += 1
            print(f"✅ Passed")
            return True, response_data

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Request timeout")
            return False, {}
        except requests.exceptions.ConnectionError:
            print(f"❌ Failed - Connection error")
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test the root API endpoint"""
        return self.run_test(
            "Root API Endpoint",
            "GET",
            "",
            200,
            expected_data_checks={
                "has_message": lambda data: "message" in data
            }
        )

    def test_categories_endpoint(self):
        """Test categories endpoint - should return 4 categories"""
        success, data = self.run_test(
            "Categories Endpoint",
            "GET", 
            "categories",
            200,
            expected_data_checks={
                "has_categories": lambda data: "categories" in data,
                "correct_count": lambda data: len(data.get("categories", [])) == 4,
                "expected_categories": lambda data: all(cat in data.get("categories", []) for cat in self.expected_categories)
            }
        )
        
        if success:
            print(f"   Categories found: {data.get('categories', [])}")
            print(f"   Category counts: {data.get('counts', {})}")
        
        return success, data

    def test_quiz_questions(self, category):
        """Test getting quiz questions for a category"""
        success, data = self.run_test(
            f"Quiz Questions for {category}",
            "GET",
            f"quiz/{category}",
            200,
            expected_data_checks={
                "is_list": lambda data: isinstance(data, list),
                "correct_count": lambda data: len(data) == 10,
                "has_required_fields": lambda data: all(
                    "id" in q and "question_text" in q and "options" in q 
                    for q in data
                ),
                "correct_options_count": lambda data: all(
                    len(q.get("options", [])) == 4 for q in data
                )
            }
        )
        
        if success:
            print(f"   Questions received: {len(data)}")
            if data:
                print(f"   Sample question: {data[0].get('question_text', '')[:50]}...")
        
        return success, data

    def test_submit_quiz(self, category):
        """Test quiz submission"""
        # Create sample submission data
        submission_data = {
            "username": f"TestUser_{datetime.now().strftime('%H%M%S')}",
            "category": category,
            "answers": [0, 1, 2, 3, 0, 1, 2, 3, 0, 1],  # Sample answers
            "time_taken": 180  # 3 minutes
        }
        
        success, data = self.run_test(
            f"Submit Quiz for {category}",
            "POST",
            "submit-quiz",
            200,
            data=submission_data,
            expected_data_checks={
                "has_score": lambda data: "score" in data,
                "has_total": lambda data: "total_questions" in data,
                "has_percentage": lambda data: "percentage" in data,
                "has_time": lambda data: "time_taken" in data,
                "valid_score": lambda data: 0 <= data.get("score", -1) <= 10
            }
        )
        
        if success:
            print(f"   Score: {data.get('score', 0)}/10 ({data.get('percentage', 0)}%)")
            print(f"   Time taken: {data.get('time_taken', 0)}s")
        
        return success, data

    def test_leaderboard(self, category):
        """Test leaderboard endpoint"""
        success, data = self.run_test(
            f"Leaderboard for {category}",
            "GET",
            f"leaderboard/{category}",
            200,
            expected_data_checks={
                "has_leaderboard": lambda data: "leaderboard" in data,
                "is_list": lambda data: isinstance(data.get("leaderboard", []), list),
                "valid_entries": lambda data: all(
                    "rank" in entry and "username" in entry and "score" in entry
                    for entry in data.get("leaderboard", [])
                )
            }
        )
        
        if success:
            leaderboard = data.get("leaderboard", [])
            print(f"   Leaderboard entries: {len(leaderboard)}")
            if leaderboard:
                top_entry = leaderboard[0]
                print(f"   Top player: {top_entry.get('username', 'N/A')} - {top_entry.get('score', 0)}/10")
        
        return success, data

    def test_correct_answers(self, category):
        """Test correct answers endpoint"""
        success, data = self.run_test(
            f"Correct Answers for {category}",
            "GET",
            f"quiz/{category}/answers",
            200,
            expected_data_checks={
                "has_answers": lambda data: "answers" in data,
                "is_list": lambda data: isinstance(data.get("answers", []), list),
                "correct_count": lambda data: len(data.get("answers", [])) == 10,
                "valid_structure": lambda data: all(
                    "question_text" in ans and "options" in ans and 
                    "correct_answer" in ans and "correct_option" in ans
                    for ans in data.get("answers", [])
                )
            }
        )
        
        if success:
            answers = data.get("answers", [])
            print(f"   Answer entries: {len(answers)}")
            if answers:
                sample = answers[0]
                print(f"   Sample: {sample.get('question_text', '')[:50]}...")
                print(f"   Correct: {sample.get('correct_option', 'N/A')}")
        
        return success, data

    def run_comprehensive_test(self):
        """Run all tests in sequence"""
        print("🚀 Starting Quiz Platform API Comprehensive Testing")
        print("=" * 60)
        
        # Test 1: Root endpoint
        self.test_root_endpoint()
        
        # Test 2: Categories
        success, categories_data = self.test_categories_endpoint()
        if not success:
            print("\n❌ Categories test failed - stopping further tests")
            return False
        
        categories = categories_data.get("categories", [])
        
        # Test 3-6: Test each category's endpoints
        for category in categories:
            print(f"\n📚 Testing category: {category}")
            print("-" * 40)
            
            # Test quiz questions
            quiz_success, _ = self.test_quiz_questions(category)
            
            # Test quiz submission
            submit_success, _ = self.test_submit_quiz(category)
            
            # Test leaderboard (should work after submission)
            leaderboard_success, _ = self.test_leaderboard(category)
            
            # Test correct answers
            answers_success, _ = self.test_correct_answers(category)
            
            if not all([quiz_success, submit_success, leaderboard_success, answers_success]):
                print(f"\n⚠️  Some tests failed for category: {category}")
        
        return True

def main():
    print("Quiz Platform API Testing")
    print("Backend URL: https://speedquiz-1.preview.emergentagent.com")
    print("=" * 60)
    
    tester = QuizPlatformAPITester()
    
    try:
        tester.run_comprehensive_test()
    except KeyboardInterrupt:
        print("\n\n⏹️  Testing interrupted by user")
    except Exception as e:
        print(f"\n\n💥 Unexpected error during testing: {str(e)}")
    
    # Print final results
    print("\n" + "=" * 60)
    print("📊 FINAL TEST RESULTS")
    print("=" * 60)
    print(f"Tests Run: {tester.tests_run}")
    print(f"Tests Passed: {tester.tests_passed}")
    print(f"Tests Failed: {tester.tests_run - tester.tests_passed}")
    print(f"Success Rate: {(tester.tests_passed / tester.tests_run * 100):.1f}%" if tester.tests_run > 0 else "No tests run")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed! Backend API is working correctly.")
        return 0
    else:
        print("❌ Some tests failed. Please check the backend implementation.")
        return 1

if __name__ == "__main__":
    sys.exit(main())