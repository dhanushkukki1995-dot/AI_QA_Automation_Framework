class DummyJSONEndpoints:
    """Centralized API endpoints for DummyJSON."""

    # ==========================================
    # PRODUCT ENDPOINTS
    # ==========================================

    PRODUCTS = "/products"

    PRODUCT_BY_ID = "/products/{product_id}"

    ADD_PRODUCT = "/products/add"

    SEARCH_PRODUCTS = "/products/search"

    PRODUCT_CATEGORIES = "/products/categories"

    CATEGORY_LIST = "/products/category-list"

    PRODUCTS_BY_CATEGORY = "/products/category/{category}"

    # ==========================================
    # USER ENDPOINTS
    # ==========================================

    USERS = "/users"

    USER_BY_ID = "/users/{user_id}"

    ADD_USER = "/users/add"

    SEARCH_USERS = "/users/search"

    FILTER_USERS = "/users/filter"

    USER_CARTS = "/users/{user_id}/carts"

    USER_POSTS = "/users/{user_id}/posts"

    USER_TODOS = "/users/{user_id}/todos"

    # ==========================================
    # AUTHENTICATION ENDPOINTS
    # ==========================================

    LOGIN = "/auth/login"

    CURRENT_USER = "/auth/me"

    REFRESH_TOKEN = "/auth/refresh"
