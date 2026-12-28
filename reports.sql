-- Most borrowed books
SELECT b.title, COUNT(l.id) AS times FROM library_book b
JOIN library_loan l ON l.book_id = b.id GROUP BY b.id, b.title ORDER BY times DESC;

-- Books not yet returned
SELECT u.username, b.title, l.borrowed_at FROM library_loan l
JOIN auth_user u ON u.id = l.student_id
JOIN library_book b ON b.id = l.book_id
WHERE l.returned_at IS NULL ORDER BY l.borrowed_at;
