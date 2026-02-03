"""
Evidence retrieval from multiple sources with NewsAPI, GNews, and Wikipedia
"""
import aiohttp
import re
from typing import List
from app.models import EvidenceSource
from app.config import settings
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class EvidenceRetriever:
    """Retrieve evidence from news APIs, Wikipedia, and other sources"""
    
    def __init__(self):
        self.logger = logger
        self.newsapi_key = getattr(settings, 'NEWSAPI_KEY', None)
        self.gnews_api_key = settings.GNEWS_API_KEY
        self.trusted_domains = settings.TRUSTED_DOMAINS
        
        # User-Agent for Wikipedia API (required to avoid 403 errors)
        self.headers = {
            'User-Agent': 'TruthLens/1.0 (Fact-checking application; educational purpose)'
        }
    
    async def gather_evidence(
        self, 
        claim: str, 
        entities: List[str]
    ) -> List[EvidenceSource]:
        """Gather evidence from all available sources with improved strategy"""
        
        evidence = []
        
        # Strategy 1: Search Wikipedia FIRST (most reliable for historical facts)
        self.logger.info("Searching Wikipedia...")
        
        # Search with claim keywords
        wiki_claim_evidence = await self._search_wikipedia_by_claim(claim)
        evidence.extend(wiki_claim_evidence)
        
        # Search with entities
        wiki_evidence = await self._search_wikipedia(entities)
        evidence.extend(wiki_evidence)
        
        # If Wikipedia found good results, prioritize them
        wiki_count = len([e for e in evidence if e.source_type == 'wikipedia'])
        self.logger.info(f"Wikipedia provided {wiki_count} sources")
        
        # Strategy 2: Only search news if Wikipedia didn't find enough
        if wiki_count < 2:
            self.logger.info("Searching news sources for additional evidence...")
            
            # Try NewsAPI
            if self.newsapi_key:
                newsapi_evidence = await self._search_newsapi(claim)
                evidence.extend(newsapi_evidence)
            
            # Try GNews as backup
            if len(evidence) < 5:
                gnews_evidence = await self._search_gnews(claim)
                evidence.extend(gnews_evidence)
        
        # Strategy 3: Add government sources if relevant
        gov_evidence = await self._check_government_sources(claim, entities)
        evidence.extend(gov_evidence)
        
        # Remove duplicates based on URL
        seen_urls = set()
        unique_evidence = []
        for e in evidence:
            if e.url not in seen_urls:
                seen_urls.add(e.url)
                unique_evidence.append(e)
        
        # Sort by reliability score
        unique_evidence.sort(key=lambda x: x.reliability_score, reverse=True)
        
        self.logger.info(f"Total unique evidence: {len(unique_evidence)} sources")
        
        return unique_evidence[:settings.MAX_EVIDENCE_SOURCES]
    
    async def _search_newsapi(self, query: str) -> List[EvidenceSource]:
        """Search using NewsAPI.org (Primary news source)"""
        
        if not self.newsapi_key:
            self.logger.info("NewsAPI key not configured, skipping")
            return []
        
        try:
            # Extract year and build better query
            year_match = re.search(r'\b(19|20)\d{2}\b', query)
            search_query = query
            
            if year_match:
                year = year_match.group()
                # Add contextual keywords for better results
                if "won" in query.lower() or "win" in query.lower():
                    search_query = f"{query} winner champion"
            
            async with aiohttp.ClientSession() as session:
                params = {
                    'q': search_query,
                    'apiKey': self.newsapi_key,
                    'language': 'en',
                    'pageSize': 5,
                    'sortBy': 'relevancy'
                }
                
                async with session.get(
                    settings.NEWSAPI_URL,
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    
                    if response.status != 200:
                        error_text = await response.text()
                        self.logger.error(f"NewsAPI error {response.status}: {error_text}")
                        return []
                    
                    data = await response.json()
                    
                    if data.get('status') != 'ok':
                        self.logger.error(f"NewsAPI returned error: {data.get('message')}")
                        return []
                    
                    articles = data.get('articles', [])
                    evidence = []
                    
                    for article in articles:
                        title = article.get('title', '')
                        url = article.get('url', '')
                        description = article.get('description', '')
                        published_at = article.get('publishedAt', '')
                        
                        # Skip if no description
                        if not description:
                            continue
                        
                        # Filter by year if specified
                        if year_match:
                            year = year_match.group()
                            article_text = f"{title} {description}".lower()
                            
                            # Skip articles about different years
                            other_years = re.findall(r'\b(20\d{2})\b', article_text)
                            if other_years and year not in other_years[:2]:
                                self.logger.info(f"Filtering out article about {other_years}: {title[:50]}")
                                continue
                        
                        source_domain = self._extract_domain(url)
                        reliability = self._calculate_reliability(source_domain)
                        
                        # Add publication date to snippet
                        snippet = description[:200]
                        if published_at:
                            snippet += f" (Published: {published_at[:10]})"
                        
                        evidence.append(EvidenceSource(
                            title=title,
                            url=url,
                            snippet=snippet,
                            source_type='news',
                            reliability_score=reliability
                        ))
                    
                    self.logger.info(f"NewsAPI found {len(evidence)} relevant articles")
                    return evidence
        
        except Exception as e:
            self.logger.error(f"NewsAPI search error: {str(e)}")
            return []
    
    async def _search_gnews(self, query: str) -> List[EvidenceSource]:
        """Search using GNews API with aggressive year filtering"""
        
        if not self.gnews_api_key:
            self.logger.warning("GNews API key not configured")
            return []
        
        try:
            # Extract year
            year_match = re.search(r'\b(19|20)\d{2}\b', query)
            target_year = year_match.group() if year_match else None
            
            if not target_year:
                # No year specified, use original query
                search_queries = [query]
            else:
                # Build queries that emphasize the target year
                base_query = query.replace(target_year, '').strip()
                search_queries = [
                    f"{base_query} {target_year} winner",
                    f"{base_query} won {target_year}",
                    f"{target_year} {base_query}"
                ]
            
            all_evidence = []
            
            async with aiohttp.ClientSession() as session:
                for search_query in search_queries[:2]:
                    params = {
                        'q': search_query,
                        'token': self.gnews_api_key,
                        'lang': 'en',
                        'max': 5,
                        'sortby': 'relevance'
                    }
                    
                    try:
                        async with session.get(
                            settings.GNEWS_API_URL,
                            params=params,
                            timeout=aiohttp.ClientTimeout(total=5)
                        ) as response:
                            
                            if response.status != 200:
                                continue
                            
                            data = await response.json()
                            articles = data.get('articles', [])
                            
                            for article in articles:
                                title = article.get('title', '')
                                url = article.get('url', '')
                                description = article.get('description', '')
                                pub_date = article.get('publishedAt', '')
                                
                                # STRICT year filtering
                                if target_year:
                                    article_text = f"{title} {description}".lower()
                                    
                                    # Check if article mentions the target year
                                    if target_year not in article_text:
                                        self.logger.info(f"Skipping - no mention of {target_year}: {title[:50]}")
                                        continue
                                    
                                    # Find all years mentioned
                                    all_years = re.findall(r'\b(20\d{2})\b', article_text)
                                    
                                    # Skip if other years are mentioned more prominently
                                    if all_years:
                                        # Count occurrences
                                        target_count = all_years.count(target_year)
                                        other_counts = sum(1 for y in all_years if y != target_year)
                                        
                                        if other_counts > target_count:
                                            self.logger.info(f"Skipping - focuses on other years: {title[:50]}")
                                            continue
                                    
                                    # Additional check: if article mentions "2026" at all, skip it
                                    # (since 2026 is the NEXT tournament)
                                    if "2026" in article_text and target_year != "2026":
                                        self.logger.info(f"Skipping - mentions 2026: {title[:50]}")
                                        continue
                                
                                source_domain = self._extract_domain(url)
                                reliability = self._calculate_reliability(source_domain)
                                
                                snippet = description[:200]
                                if pub_date:
                                    snippet += f" (Published: {pub_date[:10]})"
                                
                                all_evidence.append(EvidenceSource(
                                    title=title,
                                    url=url,
                                    snippet=snippet,
                                    source_type='news',
                                    reliability_score=reliability
                                ))
                    except Exception as e:
                        self.logger.error(f"GNews query failed: {str(e)}")
                        continue
            
            self.logger.info(f"GNews found {len(all_evidence)} filtered articles")
            return all_evidence[:5]
        
        except Exception as e:
            self.logger.error(f"GNews search error: {str(e)}")
            return []
    
    async def _search_wikipedia(self, entities: List[str]) -> List[EvidenceSource]:
        """Search Wikipedia for entities with enhanced content retrieval"""
        
        if not entities:
            return []
        
        evidence = []
        
        try:
            async with aiohttp.ClientSession() as session:
                for entity in entities[:3]:
                    params = {
                        'action': 'query',
                        'format': 'json',
                        'list': 'search',
                        'srsearch': entity,
                        'srlimit': 2,
                        'srprop': 'snippet'
                    }
                    
                    async with session.get(
                        'https://en.wikipedia.org/w/api.php',
                        params=params,
                        headers=self.headers,
                        timeout=aiohttp.ClientTimeout(total=3)
                    ) as response:
                        
                        if response.status != 200:
                            continue
                        
                        data = await response.json()
                        results = data.get('query', {}).get('search', [])
                        
                        for result in results:
                            page_title = result.get('title', '')
                            
                            # Get page extract
                            content_params = {
                                'action': 'query',
                                'format': 'json',
                                'prop': 'extracts',
                                'exintro': '1',
                                'explaintext': '1',
                                'titles': page_title
                            }
                            
                            async with session.get(
                                'https://en.wikipedia.org/w/api.php',
                                params=content_params,
                                headers=self.headers,
                                timeout=aiohttp.ClientTimeout(total=2)
                            ) as content_response:
                                
                                if content_response.status == 200:
                                    content_data = await content_response.json()
                                    pages = content_data.get('query', {}).get('pages', {})
                                    
                                    for page_id, page_data in pages.items():
                                        extract = page_data.get('extract', '')
                                        
                                        if extract:
                                            evidence.append(EvidenceSource(
                                                title=f"Wikipedia: {page_title}",
                                                url=f"https://en.wikipedia.org/wiki/{page_title.replace(' ', '_')}",
                                                snippet=extract[:300] + "..." if len(extract) > 300 else extract,
                                                source_type='wikipedia',
                                                reliability_score=0.85
                                            ))
                
                self.logger.info(f"Wikipedia found {len(evidence)} articles from entities")
        
        except Exception as e:
            self.logger.error(f"Wikipedia entity search error: {str(e)}")
        
        return evidence
    
    async def _search_wikipedia_by_claim(self, claim: str) -> List[EvidenceSource]:
        """Search Wikipedia using full claim context with direct page fetching"""
        
        evidence = []
        
        try:
            claim_lower = claim.lower()
            
            # Extract year if present
            year_match = re.search(r'\b(19|20)\d{2}\b', claim)
            year = year_match.group() if year_match else None
            
            # Build both search queries AND direct page titles
            search_queries = []
            direct_pages = []
            
            # For T20 World Cup claims
            if ('t20' in claim_lower or 'world cup' in claim_lower) and ('cricket' in claim_lower or 'india' in claim_lower):
                if year:
                    # Try direct page names first (faster and more reliable)
                    direct_pages.extend([
                        f"{year} ICC Men's T20 World Cup",
                        f"{year} T20 World Cup",
                        f"ICC Men's T20 World Cup {year}",
                    ])
                    
                    # Also add search queries as backup
                    search_queries.extend([
                        f"T20 World Cup {year}",
                        f"ICC T20 Cricket World Cup {year}",
                    ])
            
            # General fallback
            if not direct_pages and not search_queries:
                stop_words = {'the', 'a', 'an', 'is', 'was', 'are', 'were', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'that', 'this'}
                words = claim_lower.split()
                key_terms = [w for w in words if w not in stop_words and len(w) > 3]
                if key_terms:
                    search_queries.append(' '.join(key_terms[:5]))
            
            async with aiohttp.ClientSession() as session:
                # Strategy 1: Try direct page fetches first (most reliable)
                for page_title in direct_pages:
                    try:
                        self.logger.info(f"Trying direct Wikipedia page: {page_title}")
                        
                        params = {
                            'action': 'query',
                            'format': 'json',
                            'prop': 'extracts|info',
                            'exintro': '1',
                            'explaintext': '1',
                            'inprop': 'url',
                            'titles': page_title,
                            'redirects': '1'
                        }
                        
                        async with session.get(
                            'https://en.wikipedia.org/w/api.php',
                            params=params,
                            headers=self.headers,
                            timeout=aiohttp.ClientTimeout(total=10)
                        ) as response:
                            
                            if response.status != 200:
                                self.logger.error(f"Wikipedia API error: {response.status}")
                                continue
                            
                            data = await response.json()
                            self.logger.info(f"Wikipedia response keys: {data.keys()}")
                            
                            pages = data.get('query', {}).get('pages', {})
                            
                            for page_id, page_data in pages.items():
                                self.logger.info(f"Page ID: {page_id}, Title: {page_data.get('title', 'Unknown')}")
                                
                                # Check if page exists (page_id != -1)
                                if page_id == '-1' or 'missing' in page_data:
                                    self.logger.info(f"Page not found: {page_title}")
                                    continue
                                
                                extract = page_data.get('extract', '')
                                actual_title = page_data.get('title', page_title)
                                page_url = page_data.get('fullurl', f"https://en.wikipedia.org/wiki/{actual_title.replace(' ', '_')}")
                                
                                if extract and len(extract) > 100:
                                    self.logger.info(f"✓ Found Wikipedia page: {actual_title} ({len(extract)} chars)")
                                    
                                    evidence.append(EvidenceSource(
                                        title=f"Wikipedia: {actual_title}",
                                        url=page_url,
                                        snippet=extract[:400] + "..." if len(extract) > 400 else extract,
                                        source_type='wikipedia',
                                        reliability_score=0.90
                                    ))
                                    
                                    # If we found a good direct page, return it
                                    if len(evidence) >= 1:
                                        self.logger.info(f"Returning {len(evidence)} Wikipedia results")
                                        return evidence
                                else:
                                    self.logger.warning(f"Extract too short: {len(extract)} chars")
                    
                    except Exception as e:
                        self.logger.error(f"Direct page fetch failed for {page_title}: {str(e)}")
                        import traceback
                        self.logger.error(traceback.format_exc())
                        continue
                
                # Strategy 2: If direct pages didn't work, try search
                if not evidence:
                    for search_query in search_queries[:2]:
                        self.logger.info(f"Searching Wikipedia for: {search_query}")
                        
                        params = {
                            'action': 'query',
                            'format': 'json',
                            'list': 'search',
                            'srsearch': search_query,
                            'srlimit': 3,
                            'srprop': 'snippet'
                        }
                        
                        async with session.get(
                            'https://en.wikipedia.org/w/api.php',
                            params=params,
                            headers=self.headers,
                            timeout=aiohttp.ClientTimeout(total=5)
                        ) as response:
                            
                            if response.status != 200:
                                continue
                            
                            data = await response.json()
                            results = data.get('query', {}).get('search', [])
                            
                            for result in results:
                                page_title = result.get('title', '')
                                
                                # Get full extract
                                extract_params = {
                                    'action': 'query',
                                    'format': 'json',
                                    'prop': 'extracts',
                                    'exintro': '1',
                                    'explaintext': '1',
                                    'titles': page_title
                                }
                                
                                async with session.get(
                                    'https://en.wikipedia.org/w/api.php',
                                    params=extract_params,
                                    headers=self.headers,
                                    timeout=aiohttp.ClientTimeout(total=3)
                                ) as extract_response:
                                    
                                    if extract_response.status == 200:
                                        extract_data = await extract_response.json()
                                        pages = extract_data.get('query', {}).get('pages', {})
                                        
                                        for page_id, page_data in pages.items():
                                            extract = page_data.get('extract', '')
                                            
                                            # Verify year match if specified
                                            if year:
                                                if year in extract or year in page_title:
                                                    evidence.append(EvidenceSource(
                                                        title=f"Wikipedia: {page_title}",
                                                        url=f"https://en.wikipedia.org/wiki/{page_title.replace(' ', '_')}",
                                                        snippet=extract[:400] + "..." if len(extract) > 400 else extract,
                                                        source_type='wikipedia',
                                                        reliability_score=0.88
                                                    ))
                                            else:
                                                evidence.append(EvidenceSource(
                                                    title=f"Wikipedia: {page_title}",
                                                    url=f"https://en.wikipedia.org/wiki/{page_title.replace(' ', '_')}",
                                                    snippet=extract[:400] + "..." if len(extract) > 400 else extract,
                                                    source_type='wikipedia',
                                                    reliability_score=0.88
                                                ))
                            
                            if len(evidence) >= 2:
                                break
                
                self.logger.info(f"Wikipedia search found {len(evidence)} relevant articles")
        
        except Exception as e:
            self.logger.error(f"Wikipedia claim search error: {str(e)}")
        
        return evidence
    
    async def _check_government_sources(
        self,
        claim: str,
        entities: List[str]
    ) -> List[EvidenceSource]:
        """Check for government and official sources"""
        
        evidence = []
        claim_lower = claim.lower()
        
        # Health-related claims
        if any(word in claim_lower for word in ['covid', 'vaccine', 'health', 'disease', 'virus']):
            evidence.append(EvidenceSource(
                title="World Health Organization (WHO) - Official Health Information",
                url="https://www.who.int",
                snippet="For verified health information, please consult WHO official sources.",
                source_type='government',
                reliability_score=0.95
            ))
        
        # Indian government claims
        if any(word in claim_lower for word in ['india', 'indian', 'delhi', 'mumbai', 'modi']):
            evidence.append(EvidenceSource(
                title="Press Information Bureau - Government of India",
                url="https://pib.gov.in",
                snippet="Official press releases and information from the Government of India.",
                source_type='government',
                reliability_score=0.90
            ))
        
        return evidence
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.netloc.replace('www.', '')
        except:
            return ''
    
    def _calculate_reliability(self, domain: str) -> float:
        """Calculate source reliability score based on domain"""
        
        # Highest tier - trusted sources
        if any(trusted in domain for trusted in self.trusted_domains):
            return 0.95
        
        # High tier - major news organizations
        high_tier = [
            'nytimes.com', 'washingtonpost.com', 'theguardian.com',
            'bbc.co.uk', 'bbc.com', 'reuters.com', 'apnews.com',
            'thehindu.com', 'indianexpress.com', 'hindustantimes.com',
            'ndtv.com', 'economictimes.com'
        ]
        if any(source in domain for source in high_tier):
            return 0.85
        
        # Medium tier - established news sites
        medium_tier = [
            'cnn.com', 'foxnews.com', 'aljazeera.com',
            'timesofindia.com', 'deccanherald.com',
            'news18.com', 'indiatoday.in'
        ]
        if any(source in domain for source in medium_tier):
            return 0.75
        
        # Sports news
        if any(sports in domain for sports in ['espn', 'cricinfo', 'cricbuzz']):
            return 0.80
        
        # Default moderate reliability
        return 0.60