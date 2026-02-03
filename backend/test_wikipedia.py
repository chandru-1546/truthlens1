"""
Test Wikipedia API access
Run this to verify Wikipedia is working
"""
import asyncio
import aiohttp


async def test_wikipedia():
    """Test if Wikipedia API is accessible"""
    
    print("Testing Wikipedia API access...\n")
    
    # Test 1: Direct page fetch
    print("Test 1: Fetching '2024 ICC Men's T20 World Cup' page directly...")
    
    # Set User-Agent header (required by Wikipedia)
    headers = {
        'User-Agent': 'TruthLens/1.0 (Fact-checking application; educational purpose)'
    }
    
    async with aiohttp.ClientSession() as session:
        # ALL parameters must be strings for aiohttp
        params = {
            'action': 'query',
            'format': 'json',
            'prop': 'extracts',
            'exintro': '1',  # String, not boolean
            'explaintext': '1',  # String, not boolean
            'titles': "2024 ICC Men's T20 World Cup",
            'redirects': '1'  # String, not integer
        }
        
        try:
            async with session.get(
                'https://en.wikipedia.org/w/api.php',
                params=params,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                
                print(f"Status: {response.status}")
                
                if response.status == 200:
                    data = await response.json()
                    pages = data.get('query', {}).get('pages', {})
                    
                    for page_id, page_data in pages.items():
                        if page_id != '-1':
                            title = page_data.get('title', 'Unknown')
                            extract = page_data.get('extract', '')
                            
                            print(f"✓ Page found: {title}")
                            print(f"✓ Content length: {len(extract)} characters")
                            print(f"\nFirst 500 characters:")
                            print(extract[:500])
                            print("\n✓ SUCCESS: Wikipedia API is working!")
                            return True
                        else:
                            print("✗ Page not found (page_id = -1)")
                            print("This means the page doesn't exist or title is wrong")
                else:
                    print(f"✗ HTTP Error: {response.status}")
                    error_text = await response.text()
                    print(error_text[:500])
        
        except Exception as e:
            print(f"✗ ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    # Test 2: Search
    print("\n\nTest 2: Searching for 'T20 World Cup 2024'...")
    async with aiohttp.ClientSession() as session:
        params = {
            'action': 'query',
            'format': 'json',
            'list': 'search',
            'srsearch': 'T20 World Cup 2024',
            'srlimit': '5'  # String
        }
        
        try:
            async with session.get(
                'https://en.wikipedia.org/w/api.php',
                params=params,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    results = data.get('query', {}).get('search', [])
                    
                    print(f"✓ Found {len(results)} search results:")
                    for i, result in enumerate(results, 1):
                        print(f"  {i}. {result.get('title', 'Unknown')}")
                    
                    if results:
                        print("\n✓ SUCCESS: Wikipedia search is working!")
                        return True
                else:
                    print(f"✗ Search failed with status: {response.status}")
        
        except Exception as e:
            print(f"✗ Search ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
    
    return False


if __name__ == "__main__":
    result = asyncio.run(test_wikipedia())
    
    if result:
        print("\n" + "="*50)
        print("✓ Wikipedia API is accessible and working!")
        print("="*50)
    else:
        print("\n" + "="*50)
        print("✗ Wikipedia API test FAILED")
        print("="*50)
        print("\nPossible causes:")
        print("1. Internet connection issue")
        print("2. Wikipedia is blocked in your network")
        print("3. Firewall blocking Wikipedia API")
        print("4. DNS resolution issue")
        print("\nTry opening https://en.wikipedia.org in your browser")
        print("If that works, the issue is with the Python code.")