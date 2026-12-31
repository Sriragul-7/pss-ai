HISTORY_WEEKS = 12
HORIZON_WEEKS = 4
SIMULATIONS = 1000
MAKE_DAYS = 7
PAAVU_PER_DAY = 2
ALPHA = 0.5
BETA = 0.2
DAMPING = 0.8
SPARSE_WEEKS = 6
PRIOR_WEEKS = 4
SIGMA_FLOOR_RATIO = 0.10
# Reporting percentiles are independent of the P20 scheduling deadline.
QUANTILES = (0.10, 0.50, 0.90)
RISK_QUANTILE = 0.2
HIGH_RISK = 0.5
IDLE_DAY_LIMIT = 1
DAYS_PER_WEEK = 7
MAX_WEEKS = 104
CENTRAL = "Paavu Warehouse - PS&S"
RUNNING = ("Assigned", "In Production", "Near Completion")
ROLES = ("Pattudai Production Manager", "Managing Director")
FESTIVALS = (
    ((1, 10), (1, 20), 0.6),   # Pongal
    ((10, 25), (11, 5), 0.6), # Deepavali
    ((4, 10), (4, 16), 0.7),  # Tamil New Year
)
DEMO_SEED = "Pattudai weekly demonstration"
