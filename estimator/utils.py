def get_variance_pct(numerator, denominator):
    return (
        round((numerator - denominator) / denominator, 4) * 100
        if denominator else None
    )
