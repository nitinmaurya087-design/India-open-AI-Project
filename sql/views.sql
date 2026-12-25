-- Reusable analytical views for Zippto Night Owl
CREATE OR REPLACE VIEW v_order_economics AS
SELECT
    o.*,
    COALESCE(r.gmv, 0.0) AS refund_gmv,
    (o.gmv + COALESCE(r.gmv, 0.0)) AS net_gmv,
    ( 0.22 * (o.gmv - o.discount) + o.delivery_fee ) AS net_revenue,
    rc.rider_cost_per_order,
    7.0 AS packaging_cost_per_order,
    e.experiment_group
FROM cleaned_orders o
LEFT JOIN cleaned_refunds r ON o.order_id = REPLACE(r.order_id, '-R', '')
LEFT JOIN cost_rider_by_hour rc ON o.order_hour_ist = rc.hour
LEFT JOIN experiment_assignment e ON o.customer_id = e.customer_id;
