import React, { useState, useEffect, useCallback } from 'react';
import './App.css';
import axios from 'axios';
import { Timer, Trophy, Brain, Clock, CheckCircle, XCircle, ArrowRight, Home, Target } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const QuizPlatform = () => {
  const [currentScreen, setCurrentScreen] = useState('home'); // home, quiz, results, leaderboard
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('');
  const [questions, setQuestions] = useState([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [userAnswers, setUserAnswers] = useState([]);
  const [timeLeft, setTimeLeft] = useState(30);
  const [quizStartTime, setQuizStartTime] = useState(null);
  const [username, setUsername] = useState('');
  const [quizResults, setQuizResults] = useState(null);
  const [leaderboard, setLeaderboard] = useState([]);
  const [correctAnswers, setCorrectAnswers] = useState([]);
  const [loading, setLoading] = useState(false);

  // Fetch categories on component mount
  useEffect(() => {
    fetchCategories();
  }, []);

  // Timer effect
  useEffect(() => {
    if (currentScreen === 'quiz' && timeLeft > 0) {
      const timer = setTimeout(() => {
        setTimeLeft(timeLeft - 1);
      }, 1000);
      return () => clearTimeout(timer);
    } else if (currentScreen === 'quiz' && timeLeft === 0) {
      handleTimeUp();
    }
  }, [timeLeft, currentScreen]);

  const fetchCategories = async () => {
    try {
      const response = await axios.get(`${API}/categories`);
      setCategories(response.data.categories || []);
    } catch (error) {
      console.error('Error fetching categories:', error);
    }
  };

  const startQuiz = async (category) => {
    if (!username.trim()) {
      alert('Please enter your username first!');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.get(`${API}/quiz/${category}`);
      setQuestions(response.data);
      setSelectedCategory(category);
      setCurrentQuestionIndex(0);
      setUserAnswers([]);
      setTimeLeft(30);
      setQuizStartTime(Date.now());
      setCurrentScreen('quiz');
    } catch (error) {
      console.error('Error starting quiz:', error);
      alert('Error starting quiz. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleAnswer = (answerIndex) => {
    const newAnswers = [...userAnswers];
    newAnswers[currentQuestionIndex] = answerIndex;
    setUserAnswers(newAnswers);

    // Move to next question or finish quiz
    if (currentQuestionIndex < questions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
      setTimeLeft(30);
    } else {
      finishQuiz(newAnswers);
    }
  };

  const handleTimeUp = () => {
    const newAnswers = [...userAnswers];
    newAnswers[currentQuestionIndex] = -1; // -1 indicates no answer

    if (currentQuestionIndex < questions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
      setTimeLeft(30);
      setUserAnswers(newAnswers);
    } else {
      finishQuiz(newAnswers);
    }
  };

  const finishQuiz = async (finalAnswers) => {
    const totalTime = Math.floor((Date.now() - quizStartTime) / 1000);
    
    try {
      const submission = {
        username: username.trim(),
        category: selectedCategory,
        answers: finalAnswers,
        time_taken: totalTime
      };

      const response = await axios.post(`${API}/submit-quiz`, submission);
      setQuizResults(response.data);
      
      // Fetch correct answers for review
      const answersResponse = await axios.get(`${API}/quiz/${selectedCategory}/answers`);
      setCorrectAnswers(answersResponse.data.answers || []);
      
      setCurrentScreen('results');
    } catch (error) {
      console.error('Error submitting quiz:', error);
      alert('Error submitting quiz. Please try again.');
    }
  };

  const fetchLeaderboard = async (category) => {
    try {
      const response = await axios.get(`${API}/leaderboard/${category}`);
      setLeaderboard(response.data.leaderboard || []);
      setCurrentScreen('leaderboard');
    } catch (error) {
      console.error('Error fetching leaderboard:', error);
    }
  };

  const resetQuiz = () => {
    setCurrentScreen('home');
    setQuestions([]);
    setCurrentQuestionIndex(0);
    setUserAnswers([]);
    setTimeLeft(30);
    setQuizResults(null);
    setCorrectAnswers([]);
  };

  // Home Screen
  const HomeScreen = () => (
    <div className="min-h-screen bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-800">
      <div className="container mx-auto px-4 py-8">
        <div className="text-center mb-12">
          <div className="flex justify-center items-center gap-3 mb-6">
            <Brain className="w-12 h-12 text-yellow-400" />
            <h1 className="text-6xl font-bold text-white">Quiz Master</h1>
          </div>
          <p className="text-xl text-purple-200 max-w-2xl mx-auto">
            Challenge your knowledge across multiple categories. Test your skills with timed questions and climb the leaderboard!
          </p>
        </div>

        <div className="max-w-md mx-auto mb-8">
          <div className="bg-white/20 backdrop-blur-lg rounded-2xl p-6 border border-white/30">
            <label className="block text-white text-lg font-semibold mb-3">Enter Your Username</label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="w-full px-4 py-3 rounded-xl bg-white/20 border border-white/30 text-white placeholder-white/70 focus:outline-none focus:ring-2 focus:ring-yellow-400 focus:border-transparent"
              placeholder="Your name here..."
              maxLength={20}
            />
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          {categories.map((category, index) => (
            <div
              key={category}
              className="bg-white/20 backdrop-blur-lg rounded-2xl p-6 border border-white/30 hover:bg-white/30 transition-all duration-300 cursor-pointer transform hover:scale-105 hover:shadow-2xl"
              onClick={() => startQuiz(category)}
            >
              <div className="text-center">
                <div className={`w-16 h-16 rounded-full mx-auto mb-4 flex items-center justify-center ${
                  index === 0 ? 'bg-blue-500' :
                  index === 1 ? 'bg-green-500' :
                  index === 2 ? 'bg-orange-500' : 'bg-red-500'
                }`}>
                  <Target className="w-8 h-8 text-white" />
                </div>
                <h3 className="text-xl font-bold text-white mb-2">{category}</h3>
                <p className="text-purple-200 text-sm mb-4">10 Questions • 30s Each</p>
                <div className="bg-yellow-400 text-black px-4 py-2 rounded-lg font-semibold hover:bg-yellow-300 transition-colors">
                  Start Quiz
                </div>
              </div>
            </div>
          ))}
        </div>

        <div className="text-center">
          <button
            onClick={() => categories.length > 0 && fetchLeaderboard(categories[0])}
            className="bg-gradient-to-r from-yellow-400 to-orange-500 text-black px-8 py-4 rounded-xl font-bold text-lg hover:from-yellow-300 hover:to-orange-400 transition-all duration-300 transform hover:scale-105 shadow-lg"
          >
            <Trophy className="w-6 h-6 inline mr-2" />
            View Leaderboards
          </button>
        </div>
      </div>
    </div>
  );

  // Quiz Screen
  const QuizScreen = () => (
    <div className="min-h-screen bg-gradient-to-br from-blue-900 via-indigo-900 to-purple-900">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="flex justify-between items-center mb-8">
          <div>
            <h2 className="text-3xl font-bold text-white">{selectedCategory}</h2>
            <p className="text-blue-200">Question {currentQuestionIndex + 1} of {questions.length}</p>
          </div>
          <div className="text-right">
            <div className="flex items-center gap-2 text-white text-xl font-bold mb-2">
              <Timer className="w-6 h-6" />
              {timeLeft}s
            </div>
            <div className={`w-20 h-3 rounded-full ${timeLeft > 15 ? 'bg-green-500' : timeLeft > 5 ? 'bg-yellow-500' : 'bg-red-500'}`}>
              <div 
                className="h-full bg-white rounded-full transition-all duration-1000 ease-linear"
                style={{width: `${(timeLeft / 30) * 100}%`}}
              ></div>
            </div>
          </div>
        </div>

        {/* Progress Bar */}
        <div className="w-full bg-white/20 rounded-full h-3 mb-8">
          <div 
            className="bg-gradient-to-r from-green-400 to-blue-500 h-3 rounded-full transition-all duration-500"
            style={{width: `${((currentQuestionIndex + 1) / questions.length) * 100}%`}}
          ></div>
        </div>

        {/* Question */}
        {questions[currentQuestionIndex] && (
          <div className="bg-white/20 backdrop-blur-lg rounded-2xl p-8 border border-white/30 mb-8">
            <h3 className="text-2xl font-bold text-white mb-8 leading-relaxed">
              {questions[currentQuestionIndex].question_text}
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {questions[currentQuestionIndex].options.map((option, index) => (
                <button
                  key={index}
                  onClick={() => handleAnswer(index)}
                  className="bg-white/10 hover:bg-white/20 border border-white/30 rounded-xl p-4 text-left text-white font-semibold transition-all duration-300 hover:scale-105 hover:shadow-lg"
                >
                  <span className="text-yellow-400 font-bold mr-3">{String.fromCharCode(65 + index)}.</span>
                  {option}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );

  // Results Screen
  const ResultsScreen = () => (
    <div className="min-h-screen bg-gradient-to-br from-green-900 via-emerald-900 to-teal-900">
      <div className="container mx-auto px-4 py-8">
        <div className="text-center mb-8">
          <h2 className="text-4xl font-bold text-white mb-4">Quiz Complete!</h2>
          <div className="bg-white/20 backdrop-blur-lg rounded-2xl p-8 border border-white/30 max-w-md mx-auto">
            <div className="text-6xl font-bold text-yellow-400 mb-2">
              {quizResults?.score || 0}/{questions.length}
            </div>
            <div className="text-xl text-white mb-4">
              {quizResults?.percentage || 0}% Correct
            </div>
            <div className="flex items-center justify-center gap-2 text-emerald-200">
              <Clock className="w-5 h-5" />
              Time: {quizResults?.time_taken || 0}s
            </div>
          </div>
        </div>

        {/* Answer Review */}
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 border border-white/30 mb-8">
          <h3 className="text-2xl font-bold text-white mb-6">Answer Review</h3>
          <div className="space-y-4">
            {correctAnswers.slice(0, 10).map((answer, index) => {
              const userAnswer = userAnswers[index];
              const isCorrect = userAnswer === answer.correct_answer;
              
              return (
                <div key={index} className="bg-white/10 rounded-xl p-4 border border-white/20">
                  <div className="flex items-start gap-3 mb-3">
                    {isCorrect ? 
                      <CheckCircle className="w-6 h-6 text-green-400 mt-1" /> : 
                      <XCircle className="w-6 h-6 text-red-400 mt-1" />
                    }
                    <div className="flex-1">
                      <p className="text-white font-semibold mb-2">
                        Q{index + 1}: {answer.question_text}
                      </p>
                      <p className="text-green-300">
                        <span className="font-semibold">Correct Answer:</span> {answer.correct_option}
                      </p>
                      {!isCorrect && userAnswer !== -1 && (
                        <p className="text-red-300">
                          <span className="font-semibold">Your Answer:</span> {answer.options[userAnswer]}
                        </p>
                      )}
                      {userAnswer === -1 && (
                        <p className="text-yellow-300">
                          <span className="font-semibold">Your Answer:</span> Time Out
                        </p>
                      )}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        <div className="flex justify-center gap-4">
          <button
            onClick={() => fetchLeaderboard(selectedCategory)}
            className="bg-gradient-to-r from-yellow-400 to-orange-500 text-black px-6 py-3 rounded-xl font-bold hover:from-yellow-300 hover:to-orange-400 transition-all duration-300 flex items-center gap-2"
          >
            <Trophy className="w-5 h-5" />
            View Leaderboard
          </button>
          <button
            onClick={resetQuiz}
            className="bg-white/20 text-white px-6 py-3 rounded-xl font-bold hover:bg-white/30 transition-all duration-300 flex items-center gap-2"
          >
            <Home className="w-5 h-5" />
            Back to Home
          </button>
        </div>
      </div>
    </div>
  );

  // Leaderboard Screen
  const LeaderboardScreen = () => (
    <div className="min-h-screen bg-gradient-to-br from-yellow-900 via-orange-900 to-red-900">
      <div className="container mx-auto px-4 py-8">
        <div className="text-center mb-8">
          <h2 className="text-4xl font-bold text-white mb-4">
            <Trophy className="w-10 h-10 inline mr-3 text-yellow-400" />
            Leaderboard
          </h2>
          <div className="flex justify-center gap-4 mb-6">
            {categories.map(category => (
              <button
                key={category}
                onClick={() => fetchLeaderboard(category)}
                className={`px-4 py-2 rounded-lg font-semibold transition-all ${
                  selectedCategory === category 
                    ? 'bg-yellow-400 text-black' 
                    : 'bg-white/20 text-white hover:bg-white/30'
                }`}
              >
                {category}
              </button>
            ))}
          </div>
        </div>

        <div className="bg-white/20 backdrop-blur-lg rounded-2xl p-6 border border-white/30 max-w-4xl mx-auto">
          {leaderboard.length > 0 ? (
            <div className="space-y-3">
              {leaderboard.map((entry, index) => (
                <div 
                  key={index}
                  className={`flex items-center justify-between p-4 rounded-xl ${
                    index === 0 ? 'bg-yellow-400/20 border border-yellow-400' :
                    index === 1 ? 'bg-gray-400/20 border border-gray-400' :
                    index === 2 ? 'bg-orange-400/20 border border-orange-400' :
                    'bg-white/10 border border-white/20'
                  }`}
                >
                  <div className="flex items-center gap-4">
                    <div className={`w-8 h-8 rounded-full flex items-center justify-center font-bold ${
                      index === 0 ? 'bg-yellow-400 text-black' :
                      index === 1 ? 'bg-gray-400 text-black' :
                      index === 2 ? 'bg-orange-400 text-black' :
                      'bg-white/20 text-white'
                    }`}>
                      {entry.rank}
                    </div>
                    <span className="text-white font-semibold text-lg">{entry.username}</span>
                  </div>
                  <div className="text-right">
                    <div className="text-yellow-400 font-bold text-xl">{entry.score}/10</div>
                    <div className="text-white/70 text-sm">{entry.time_taken}s</div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center text-white/70 py-8">
              No scores yet. Be the first to take a quiz!
            </div>
          )}
        </div>

        <div className="text-center mt-8">
          <button
            onClick={resetQuiz}
            className="bg-white/20 text-white px-6 py-3 rounded-xl font-bold hover:bg-white/30 transition-all duration-300 flex items-center gap-2 mx-auto"
          >
            <Home className="w-5 h-5" />
            Back to Home
          </button>
        </div>
      </div>
    </div>
  );

  // Loading Screen
  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-purple-900 to-indigo-900 flex items-center justify-center">
        <div className="text-center">
          <Brain className="w-16 h-16 text-yellow-400 mx-auto mb-4 animate-pulse" />
          <p className="text-white text-xl">Loading your quiz...</p>
        </div>
      </div>
    );
  }

  // Main Render
  switch (currentScreen) {
    case 'quiz':
      return <QuizScreen />;
    case 'results':
      return <ResultsScreen />;
    case 'leaderboard':
      return <LeaderboardScreen />;
    default:
      return <HomeScreen />;
  }
};

export default QuizPlatform;