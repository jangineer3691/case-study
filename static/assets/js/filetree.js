document.addEventListener('DOMContentLoaded', function() {
    // Get all toggle buttons
    const toggleButtons = document.querySelectorAll('.toggle-btn');
    
    toggleButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            // Find the next sibling that has the children container
            let nextElement = this.parentElement.nextElementSibling;
            
            // Navigate to the tree-children div
            while (nextElement) {
                if (nextElement.classList.contains('tree-children')) {
                    break;
                }
                nextElement = nextElement.nextElementSibling;
            }
            
            // Toggle visibility
            if (nextElement && nextElement.classList.contains('tree-children')) {
                nextElement.classList.toggle('visible');
                this.classList.toggle('open');
            }
        });
    });
    
    // Optional: Expand all directories by default
    // toggleButtons.forEach(btn => btn.click());
});