-- Q1
SELECT id, title, author
FROM books
WHERE category = 'Tamil'
ORDER BY title;

-- Q2
SELECT category, COUNT(*) AS book_count
FROM books
GROUP BY category
ORDER BY category;

-- Q3
-- AI-assisted (ChatGPT), checked by me
SELECT l.id AS loan_id, b.title, m.name, l.due_on
FROM loans l
JOIN books b ON l.book_id = b.id
JOIN members m ON l.member_id = m.id
WHERE l.returned_on IS NULL
ORDER BY l.due_on;

-- Q4
-- AI-assisted (ChatGPT), checked by me
SELECT l.id AS loan_id, b.title, m.name, l.due_on
FROM loans l
JOIN books b ON l.book_id = b.id
JOIN members m ON l.member_id = m.id
WHERE l.returned_on IS NULL
  AND l.due_on < '2026-12-06'
ORDER BY l.due_on;

-- Q5
-- AI-assisted (ChatGPT), checked by me
SELECT b.id, b.title, b.copies,
       b.copies - COUNT(l.id) AS available
FROM books b
LEFT JOIN loans l ON b.id = l.book_id
    AND l.returned_on IS NULL
GROUP BY b.id, b.title, b.copies
ORDER BY b.id;

-- Q6
-- AI-assisted (ChatGPT), checked by me
SELECT m.name, SUM(l.fine) AS total_fine
FROM members m
JOIN loans l ON m.id = l.member_id
GROUP BY m.id, m.name
HAVING SUM(l.fine) > 0
ORDER BY total_fine DESC;
