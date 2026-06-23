-- Q1

WITH cte AS (

SELECT
customer_id,
total_amount,

CASE
WHEN ROW_NUMBER() OVER(
PARTITION BY customer_id
ORDER BY checkin_date)=1
THEN 'First'

WHEN ROW_NUMBER() OVER(
PARTITION BY customer_id
ORDER BY checkin_date)=2
THEN 'Second'

ELSE 'Third+'

END seq

FROM bookings

WHERE booking_status='Completed'

)

SELECT
seq,
AVG(total_amount),
COUNT(*)

FROM cte

GROUP BY seq;


-- Q2

SELECT
property_name,
property_city,
COUNT(*) num_reviews,

AVG(

CASE

WHEN customer_segment='Corporate'

THEN review_rating/2

ELSE review_rating

END

) normalized_avg_rating

FROM bookings

WHERE review_rating IS NOT NULL

GROUP BY property_name,property_city

HAVING COUNT(*)>=20

ORDER BY normalized_avg_rating DESC

LIMIT 5;