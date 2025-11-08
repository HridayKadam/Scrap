// Platform-specific extractors for Zepto, Swiggy, and Instamart
// Extracts: Item Name, MRP, MOP, Date

(function() {
    'use strict';

    // Platform detection
    function detectPlatform() {
        const hostname = window.location.hostname.toLowerCase();
        const url = window.location.href.toLowerCase();
        
        if (hostname.includes('zepto') || url.includes('zepto')) {
            return 'zepto';
        } else if (hostname.includes('swiggy') || url.includes('swiggy')) {
            return 'swiggy';
        } else if (hostname.includes('instamart') || hostname.includes('instamart') || url.includes('instamart')) {
            return 'instamart';
        }
        return null;
    }

    // Get current date in YYYY-MM-DD format
    function getCurrentDate() {
        const now = new Date();
        const year = now.getFullYear();
        const month = String(now.getMonth() + 1).padStart(2, '0');
        const day = String(now.getDate()).padStart(2, '0');
        return `${year}-${month}-${day}`;
    }

    // Extract price from text (removes currency symbols, commas, etc.)
    function extractPrice(text) {
        if (!text) return '';
        // Remove currency symbols, commas, and extract numbers
        const cleaned = text.toString().replace(/[₹,\s]/g, '').replace(/[^\d.]/g, '');
        const price = parseFloat(cleaned);
        return isNaN(price) ? '' : price.toString();
    }

    // Zepto extractor
    function extractZeptoData() {
        const items = [];
        const currentDate = getCurrentDate();
        
        // Common Zepto selectors (may need adjustment based on actual structure)
        // Try multiple selectors to find product cards
        const productSelectors = [
            '[data-testid*="product"]',
            '.product-card',
            '.ProductCard',
            '[class*="ProductCard"]',
            '[class*="product-card"]',
            '.item-card',
            '[class*="ItemCard"]'
        ];
        
        let productElements = [];
        for (const selector of productSelectors) {
            productElements = document.querySelectorAll(selector);
            if (productElements.length > 0) break;
        }
        
        // If no specific product cards found, try to find list items or divs with product-like structure
        if (productElements.length === 0) {
            productElements = document.querySelectorAll('li, div[class*="card"], div[class*="item"]');
        }
        
        productElements.forEach((element, index) => {
            try {
                const item = {
                    'Item Name': '',
                    'MRP': '',
                    'MOP': '',
                    'Date': currentDate
                };
                
                // Extract item name - try multiple selectors
                const nameSelectors = [
                    'h1', 'h2', 'h3', 'h4',
                    '[class*="name"]',
                    '[class*="title"]',
                    '[class*="Name"]',
                    '[class*="Title"]',
                    '[data-testid*="name"]',
                    '[data-testid*="title"]'
                ];
                
                for (const selector of nameSelectors) {
                    const nameEl = element.querySelector(selector);
                    if (nameEl && nameEl.textContent.trim()) {
                        item['Item Name'] = nameEl.textContent.trim();
                        break;
                    }
                }
                
                // If no name found, try getting text from the element itself
                if (!item['Item Name']) {
                    const text = element.textContent.trim();
                    const lines = text.split('\n').filter(l => l.trim());
                    if (lines.length > 0) {
                        item['Item Name'] = lines[0].substring(0, 100); // Limit length
                    }
                }
                
                // Extract MRP - look for text containing "MRP", "₹", or price patterns
                const mrpPatterns = [
                    /MRP[:\s]*₹?\s*([\d,]+\.?\d*)/i,
                    /₹\s*([\d,]+\.?\d*)/,
                    /([\d,]+\.?\d*)\s*MRP/i
                ];
                
                const elementText = element.textContent || element.innerText || '';
                for (const pattern of mrpPatterns) {
                    const match = elementText.match(pattern);
                    if (match) {
                        item['MRP'] = extractPrice(match[1] || match[0]);
                        break;
                    }
                }
                
                // If MRP not found, look for price elements
                if (!item['MRP']) {
                    const priceSelectors = [
                        '[class*="mrp"]',
                        '[class*="MRP"]',
                        '[class*="price"]',
                        '[class*="Price"]',
                        '[data-testid*="price"]',
                        '[data-testid*="mrp"]'
                    ];
                    
                    for (const selector of priceSelectors) {
                        const priceEl = element.querySelector(selector);
                        if (priceEl) {
                            const price = extractPrice(priceEl.textContent);
                            if (price) {
                                item['MRP'] = price;
                                break;
                            }
                        }
                    }
                }
                
                // Extract MOP - look for text containing "MOP" or minimum order patterns
                const mopPatterns = [
                    /MOP[:\s]*₹?\s*([\d,]+\.?\d*)/i,
                    /Min[^\d]*Order[^\d]*₹?\s*([\d,]+\.?\d*)/i,
                    /Minimum[^\d]*Order[^\d]*₹?\s*([\d,]+\.?\d*)/i
                ];
                
                for (const pattern of mopPatterns) {
                    const match = elementText.match(pattern);
                    if (match) {
                        item['MOP'] = extractPrice(match[1] || match[0]);
                        break;
                    }
                }
                
                // If MOP not found, look for MOP elements
                if (!item['MOP']) {
                    const mopSelectors = [
                        '[class*="mop"]',
                        '[class*="MOP"]',
                        '[class*="min-order"]',
                        '[data-testid*="mop"]'
                    ];
                    
                    for (const selector of mopSelectors) {
                        const mopEl = element.querySelector(selector);
                        if (mopEl) {
                            const mop = extractPrice(mopEl.textContent);
                            if (mop) {
                                item['MOP'] = mop;
                                break;
                            }
                        }
                    }
                }
                
                // Only add item if it has at least a name or price
                if (item['Item Name'] || item['MRP'] || item['MOP']) {
                    items.push(item);
                }
            } catch (error) {
                console.error('Error extracting Zepto item:', error);
            }
        });
        
        return items;
    }

    // Swiggy extractor
    function extractSwiggyData() {
        const items = [];
        const currentDate = getCurrentDate();
        
        // Swiggy product selectors
        const productSelectors = [
            '[data-testid*="product"]',
            '.RestaurantProductCard',
            '[class*="RestaurantProductCard"]',
            '[class*="ProductCard"]',
            '[class*="product-card"]',
            '.item-card'
        ];
        
        let productElements = [];
        for (const selector of productSelectors) {
            productElements = document.querySelectorAll(selector);
            if (productElements.length > 0) break;
        }
        
        if (productElements.length === 0) {
            productElements = document.querySelectorAll('li, div[class*="card"], div[class*="item"]');
        }
        
        productElements.forEach((element) => {
            try {
                const item = {
                    'Item Name': '',
                    'MRP': '',
                    'MOP': '',
                    'Date': currentDate
                };
                
                // Extract item name
                const nameSelectors = [
                    'h1', 'h2', 'h3', 'h4',
                    '[class*="name"]',
                    '[class*="title"]',
                    '[class*="Name"]',
                    '[data-testid*="name"]'
                ];
                
                for (const selector of nameSelectors) {
                    const nameEl = element.querySelector(selector);
                    if (nameEl && nameEl.textContent.trim()) {
                        item['Item Name'] = nameEl.textContent.trim();
                        break;
                    }
                }
                
                if (!item['Item Name']) {
                    const text = element.textContent.trim();
                    const lines = text.split('\n').filter(l => l.trim());
                    if (lines.length > 0) {
                        item['Item Name'] = lines[0].substring(0, 100);
                    }
                }
                
                // Extract MRP
                const elementText = element.textContent || element.innerText || '';
                const mrpPatterns = [
                    /MRP[:\s]*₹?\s*([\d,]+\.?\d*)/i,
                    /₹\s*([\d,]+\.?\d*)/,
                    /([\d,]+\.?\d*)\s*MRP/i
                ];
                
                for (const pattern of mrpPatterns) {
                    const match = elementText.match(pattern);
                    if (match) {
                        item['MRP'] = extractPrice(match[1] || match[0]);
                        break;
                    }
                }
                
                if (!item['MRP']) {
                    const priceSelectors = [
                        '[class*="mrp"]',
                        '[class*="price"]',
                        '[class*="Price"]',
                        '[data-testid*="price"]'
                    ];
                    
                    for (const selector of priceSelectors) {
                        const priceEl = element.querySelector(selector);
                        if (priceEl) {
                            const price = extractPrice(priceEl.textContent);
                            if (price) {
                                item['MRP'] = price;
                                break;
                            }
                        }
                    }
                }
                
                // Extract MOP
                const mopPatterns = [
                    /MOP[:\s]*₹?\s*([\d,]+\.?\d*)/i,
                    /Min[^\d]*Order[^\d]*₹?\s*([\d,]+\.?\d*)/i
                ];
                
                for (const pattern of mopPatterns) {
                    const match = elementText.match(pattern);
                    if (match) {
                        item['MOP'] = extractPrice(match[1] || match[0]);
                        break;
                    }
                }
                
                if (!item['MOP']) {
                    const mopSelectors = [
                        '[class*="mop"]',
                        '[class*="min-order"]',
                        '[data-testid*="mop"]'
                    ];
                    
                    for (const selector of mopSelectors) {
                        const mopEl = element.querySelector(selector);
                        if (mopEl) {
                            const mop = extractPrice(mopEl.textContent);
                            if (mop) {
                                item['MOP'] = mop;
                                break;
                            }
                        }
                    }
                }
                
                if (item['Item Name'] || item['MRP'] || item['MOP']) {
                    items.push(item);
                }
            } catch (error) {
                console.error('Error extracting Swiggy item:', error);
            }
        });
        
        return items;
    }

    // Instamart extractor
    function extractInstamartData() {
        const items = [];
        const currentDate = getCurrentDate();
        
        // Instamart product selectors
        const productSelectors = [
            '[data-testid*="product"]',
            '.ProductCard',
            '[class*="ProductCard"]',
            '[class*="product-card"]',
            '.item-card',
            '[class*="ItemCard"]'
        ];
        
        let productElements = [];
        for (const selector of productSelectors) {
            productElements = document.querySelectorAll(selector);
            if (productElements.length > 0) break;
        }
        
        if (productElements.length === 0) {
            productElements = document.querySelectorAll('li, div[class*="card"], div[class*="item"]');
        }
        
        productElements.forEach((element) => {
            try {
                const item = {
                    'Item Name': '',
                    'MRP': '',
                    'MOP': '',
                    'Date': currentDate
                };
                
                // Extract item name
                const nameSelectors = [
                    'h1', 'h2', 'h3', 'h4',
                    '[class*="name"]',
                    '[class*="title"]',
                    '[class*="Name"]',
                    '[data-testid*="name"]'
                ];
                
                for (const selector of nameSelectors) {
                    const nameEl = element.querySelector(selector);
                    if (nameEl && nameEl.textContent.trim()) {
                        item['Item Name'] = nameEl.textContent.trim();
                        break;
                    }
                }
                
                if (!item['Item Name']) {
                    const text = element.textContent.trim();
                    const lines = text.split('\n').filter(l => l.trim());
                    if (lines.length > 0) {
                        item['Item Name'] = lines[0].substring(0, 100);
                    }
                }
                
                // Extract MRP
                const elementText = element.textContent || element.innerText || '';
                const mrpPatterns = [
                    /MRP[:\s]*₹?\s*([\d,]+\.?\d*)/i,
                    /₹\s*([\d,]+\.?\d*)/,
                    /([\d,]+\.?\d*)\s*MRP/i
                ];
                
                for (const pattern of mrpPatterns) {
                    const match = elementText.match(pattern);
                    if (match) {
                        item['MRP'] = extractPrice(match[1] || match[0]);
                        break;
                    }
                }
                
                if (!item['MRP']) {
                    const priceSelectors = [
                        '[class*="mrp"]',
                        '[class*="price"]',
                        '[class*="Price"]',
                        '[data-testid*="price"]'
                    ];
                    
                    for (const selector of priceSelectors) {
                        const priceEl = element.querySelector(selector);
                        if (priceEl) {
                            const price = extractPrice(priceEl.textContent);
                            if (price) {
                                item['MRP'] = price;
                                break;
                            }
                        }
                    }
                }
                
                // Extract MOP
                const mopPatterns = [
                    /MOP[:\s]*₹?\s*([\d,]+\.?\d*)/i,
                    /Min[^\d]*Order[^\d]*₹?\s*([\d,]+\.?\d*)/i
                ];
                
                for (const pattern of mopPatterns) {
                    const match = elementText.match(pattern);
                    if (match) {
                        item['MOP'] = extractPrice(match[1] || match[0]);
                        break;
                    }
                }
                
                if (!item['MOP']) {
                    const mopSelectors = [
                        '[class*="mop"]',
                        '[class*="min-order"]',
                        '[data-testid*="mop"]'
                    ];
                    
                    for (const selector of mopSelectors) {
                        const mopEl = element.querySelector(selector);
                        if (mopEl) {
                            const mop = extractPrice(mopEl.textContent);
                            if (mop) {
                                item['MOP'] = mop;
                                break;
                            }
                        }
                    }
                }
                
                if (item['Item Name'] || item['MRP'] || item['MOP']) {
                    items.push(item);
                }
            } catch (error) {
                console.error('Error extracting Instamart item:', error);
            }
        });
        
        return items;
    }

    // Main extraction function
    function extractPlatformData() {
        const platform = detectPlatform();
        
        if (!platform) {
            return null; // Not a supported platform
        }
        
        console.log('Detected platform:', platform);
        
        let items = [];
        switch (platform) {
            case 'zepto':
                items = extractZeptoData();
                break;
            case 'swiggy':
                items = extractSwiggyData();
                break;
            case 'instamart':
                items = extractInstamartData();
                break;
            default:
                return null;
        }
        
        console.log(`Extracted ${items.length} items from ${platform}`);
        return items;
    }

    // Export functions for use in other scripts
    window.PlatformExtractors = {
        detectPlatform: detectPlatform,
        extractPlatformData: extractPlatformData,
        extractZeptoData: extractZeptoData,
        extractSwiggyData: extractSwiggyData,
        extractInstamartData: extractInstamartData
    };

})();

