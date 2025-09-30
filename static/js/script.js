// Basic interactivity
document.addEventListener('DOMContentLoaded', function() {
    // Add to cart functionality
    const addToCartButtons = document.querySelectorAll('.add-to-cart');
    
    addToCartButtons.forEach(button => {
        button.addEventListener('click', function() {
            const productCard = this.closest('.product-card');
            const productName = productCard.querySelector('h3').textContent;
            const productPrice = productCard.querySelector('.product-price').textContent;
            
            alert(`Added ${productName} to cart! ${productPrice}`);
            
            // Here you would normally add to cart logic
            console.log('Product added to cart:', {
                name: productName,
                price: productPrice
            });
        });
    });
    
    // Search functionality
    const searchInput = document.querySelector('.search-input');
    if (searchInput) {
        searchInput.addEventListener('input', function(e) {
            console.log('Searching for:', e.target.value);
            // Implement search logic here
        });
    }
    
    // Category filter
    const categoryFilter = document.querySelector('.category-filter');
    if (categoryFilter) {
        categoryFilter.addEventListener('change', function(e) {
            console.log('Category selected:', e.target.value);
            // Implement filter logic here
        });
    }
});// Add to cart functionality
document.addEventListener('DOMContentLoaded', function() {
    // Add to cart buttons
    const addToCartButtons = document.querySelectorAll('.add-to-cart');
    
    addToCartButtons.forEach(button => {
        button.addEventListener('click', function() {
            const productId = this.getAttribute('data-product-id') || 
                            this.closest('.product-card').querySelector('button').getAttribute('data-product-id');
            
            if (!productId) {
                console.error('Product ID not found');
                return;
            }
            
            fetch(`/add-to-cart/${productId}`)
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        alert(data.message);
                        // Update cart count in navigation
                        const cartCount = document.querySelector('.cart-count');
                        if (cartCount) {
                            cartCount.textContent = `(${data.cart_count})`;
                        }
                    } else {
                        alert(data.message);
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    alert('Error adding product to cart');
                });
        });
    });
    
    // Search functionality
    const searchInput = document.querySelector('.search-input');
    if (searchInput) {
        searchInput.addEventListener('input', function(e) {
            // Implement search logic here
            console.log('Searching for:', e.target.value);
        });
    }
    
    // Category filter
    const categoryFilter = document.querySelector('.category-filter');
    if (categoryFilter) {
        categoryFilter.addEventListener('change', function(e) {
            // Implement filter logic here
            console.log('Category selected:', e.target.value);
        });
    }
});
// Mobile Menu Toggle
document.addEventListener('DOMContentLoaded', function() {
    const mobileMenuBtn = document.querySelector('.mobile-menu-btn');
    const mobileMenu = document.querySelector('.mobile-menu');
    
    if (mobileMenuBtn) {
        mobileMenuBtn.addEventListener('click', function() {
            mobileMenu.classList.toggle('active');
        });
    }
    
    // Close flash messages
    const flashCloseBtns = document.querySelectorAll('.flash-close');
    flashCloseBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            this.closest('.flash-message').remove();
        });
    });
    
    // Auto-remove flash messages after 5 seconds
    setTimeout(() => {
        const flashMessages = document.querySelectorAll('.flash-message');
        flashMessages.forEach(msg => {
            msg.style.opacity = '0';
            setTimeout(() => msg.remove(), 300);
        });
    }, 5000);
});
// Show a quick confirmation
function showAddToCartFeedback() {
    const button = document.querySelector('.add-to-cart');
    button.textContent = '✓ Added!';
    button.style.background = 'green';
    
    // Revert after 2 seconds
    setTimeout(() => {
        button.textContent = 'Add to Cart';
        button.style.background = '';
    }, 2000);
}
// Check if your remove function is working
async function removeItem(itemId) {
    try {
        const response = await fetch(`/remove-from-cart/${itemId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            // Remove item from UI
            document.querySelector(`[data-item-id="${itemId}"]`).remove();
            // Update totals
            updateOrderSummary();
        } else {
            alert('Error removing item: ' + (result.message || 'Unknown error'));
        }
    } catch (error) {
        console.error('Remove item error:', error);
        alert('Error removing item. Please try again.');
    }
}