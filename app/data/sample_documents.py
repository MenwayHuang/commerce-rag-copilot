SAMPLE_DOCUMENTS = [
    {
        "title": "Customer Service Return Policy",
        "source": "policy/return-policy.md",
        "tags": ["policy", "after-sales"],
        "text": (
            "Customers can request a seven-day no-reason return for eligible "
            "products after delivery. Accessories that affect hygiene or have "
            "clear signs of use are excluded. Customer service should first "
            "confirm the order number, product category, received date, and "
            "whether the original package and accessories are complete."
        ),
    },
    {
        "title": "Delayed Shipment SOP",
        "source": "sop/delayed-shipment.md",
        "tags": ["sop", "customer-service"],
        "text": (
            "When shipment is delayed, customer service should apologize, check "
            "warehouse status, confirm whether inventory shortage or courier "
            "delay caused the problem, and provide a new estimated delivery "
            "time. If delay exceeds forty-eight hours, offer a coupon based on "
            "service policy."
        ),
    },
    {
        "title": "Low Inventory Escalation Guide",
        "source": "ops/inventory-alert.md",
        "tags": ["ops", "inventory"],
        "text": (
            "When sku inventory drops below the safety threshold, operations "
            "should check recent sales velocity, pending purchase orders, and "
            "warehouse transfer options. High-demand skus should trigger an "
            "urgent restock workflow and notify category operations."
        ),
    },
    {
        "title": "Promotion Rules for Seasonal Campaign",
        "source": "ops/promotion-rules.md",
        "tags": ["promotion", "marketing"],
        "text": (
            "Seasonal promotion discounts cannot be combined with member-only "
            "full-reduction coupons unless the campaign config explicitly "
            "allows stacking. Operations should verify margin impact before "
            "activating stacked discounts."
        ),
    },
]


SAMPLE_PRODUCTS = [
    {
        "sku": "KB-001",
        "name": "Silent Mechanical Keyboard",
        "category": "keyboard",
        "price": 599,
        "summary": "Quiet tactile keyboard for office use with hot-swappable switches.",
        "scene_tags": ["office", "quiet", "productivity"],
    },
    {
        "sku": "HP-002",
        "name": "Wireless Noise Canceling Headphones",
        "category": "headphones",
        "price": 899,
        "summary": "Over-ear headphones with active noise canceling and long battery life.",
        "scene_tags": ["travel", "focus", "music"],
    },
    {
        "sku": "MS-003",
        "name": "Ergonomic Wireless Mouse",
        "category": "mouse",
        "price": 239,
        "summary": "Lightweight ergonomic mouse suitable for long office sessions.",
        "scene_tags": ["office", "ergonomic", "productivity"],
    },
    {
        "sku": "NB-004",
        "name": "Portable Productivity Laptop",
        "category": "laptop",
        "price": 4999,
        "summary": "Thin laptop for daily productivity with long battery life.",
        "scene_tags": ["office", "travel", "productivity"],
    },
]
