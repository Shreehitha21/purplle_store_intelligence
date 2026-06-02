# src/analytics/zones.py
import numpy as np

# Complete Store Layout Mapping
STORE_ZONES = {
    "CAM1": { # Skincare
        "Minimalist_Display": np.array([[100, 150], [400, 150], [400, 500], [100, 500]], np.int32),
        "The_Face_Shop_Aisle": np.array([[500, 100], [900, 100], [900, 600], [500, 600]], np.int32)
    },
    "CAM2": { # Makeup
        "Maybelline_Counter": np.array([[50, 50], [300, 50], [300, 300], [50, 300]], np.int32),
        "Lakme_Counter": np.array([[400, 50], [800, 50], [800, 300], [400, 300]], np.int32)
    },
    "CAM3": { # Entrance
        "Entrance_Promo_Zone": np.array([[150, 100], [550, 100], [550, 350], [150, 350]], np.int32)
    },
    "CAM4": { # Storage (We don't need polygon zones here, just person detection for Anomalies)
    },
    "CAM5": { # Billing
        "Billing_Queue": np.array([[200, 100], [600, 100], [600, 400], [200, 400]], np.int32)
    }
}