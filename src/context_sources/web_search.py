"""
Static examples used in the course demonstration. No HTTP requests.
"""

from typing import Dict, List, Optional


class WebSearchRetriever:
    """
    Web araması (Mock version - test için)
    """

    def __init__(self, max_results: int = 5, timeout: int = 10):
        self.max_results = max_results
        self.timeout = timeout

    def search(self, query: str, max_results: Optional[int] = None) -> List[Dict]:
        """
        Mock web search - gerçek implementasyon için DuckDuckGo/SerpAPI kullan
        """
        if max_results is None:
            max_results = self.max_results

        print(f"\n🔍 [MOCK] Searching web for: '{query}'")

        # Mock results (query'ye göre dinamik)
        mock_results = self._generate_mock_results(query, max_results)

        print(f"✅ Found {len(mock_results)} results (mock data)")
        return mock_results

    def _generate_mock_results(self, query: str, max_results: int) -> List[Dict]:
        """Query'ye göre mock sonuçlar üret"""

        # Keyword-based mock results
        if "react" in query.lower():
            results = [
                {
                    "title": "React Official Documentation - Hooks",
                    "url": "https://react.dev/reference/react",
                    "snippet": "Hooks let you use different React features from your components. You can either use the built-in Hooks (useState, useEffect, useContext) or combine them to build your own.",
                    "source": "react.dev",
                    "query": query,
                },
                {
                    "title": "React Hooks Tutorial - Complete Guide",
                    "url": "https://www.robinwieruch.de/react-hooks/",
                    "snippet": "A comprehensive tutorial on React Hooks including useState, useEffect, useContext, useReducer, and custom hooks. Learn best practices and common patterns.",
                    "source": "robinwieruch.de",
                    "query": query,
                },
            ]

        elif "python" in query.lower():
            results = [
                {
                    "title": "Python Async/Await Tutorial",
                    "url": "https://docs.python.org/3/library/asyncio.html",
                    "snippet": "asyncio is a library to write concurrent code using the async/await syntax. It is used as a foundation for multiple Python asynchronous frameworks.",
                    "source": "python.org",
                    "query": query,
                },
                {
                    "title": "Real Python - Async IO in Python",
                    "url": "https://realpython.com/async-io-python/",
                    "snippet": "A complete walkthrough of asynchronous programming in Python, from the basics to advanced concepts. Learn when and how to use async/await.",
                    "source": "realpython.com",
                    "query": query,
                },
            ]

        elif "django" in query.lower() or "database" in query.lower():
            results = [
                {
                    "title": "Django Database Optimization",
                    "url": "https://docs.djangoproject.com/en/stable/topics/db/optimization/",
                    "snippet": "The Django ORM provides many tools to help you get the most out of your database. This document discusses database query optimization and best practices.",
                    "source": "djangoproject.com",
                    "query": query,
                },
            ]

        elif "git" in query.lower():
            results = [
                {
                    "title": "Git Documentation - Undoing Changes",
                    "url": "https://git-scm.com/book/en/v2/Git-Basics-Undoing-Things",
                    "snippet": "Learn how to undo changes in Git using git reset, git revert, and git checkout. Understand the difference between soft, mixed, and hard resets.",
                    "source": "git-scm.com",
                    "query": query,
                },
                {
                    "title": "How to Undo Last Commit - Stack Overflow",
                    "url": "https://stackoverflow.com/questions/927358/how-do-i-undo-the-most-recent-local-commits-in-git",
                    "snippet": "Use git reset --soft HEAD~1 to undo the commit but keep changes, or git reset --hard HEAD~1 to undo everything. For pushed commits, use git revert.",
                    "source": "stackoverflow.com",
                    "query": query,
                },
            ]

        else:
            # Avoid fabricating links for topics outside the fixtures.
            results = []

        return results[:max_results]

    def search_programming_docs(self, technology: str, topic: str) -> List[Dict]:
        """Programming documentation search"""
        query = f"{technology} {topic} documentation"
        return self.search(query)

    def search_recent(self, query: str, days: int = 30) -> List[Dict]:
        """Recent content search"""
        return self.search(f"{query} recent")
