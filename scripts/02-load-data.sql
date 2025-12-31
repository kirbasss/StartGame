\set ON_ERROR_STOP on
SET search_path TO startgame;

-- Загрузка таблиц
\copy users (id, username, email, password_hash, role, created_at, is_blocked) FROM '/data/users.csv' DELIMITER ',' CSV HEADER
\copy authors (id, user_id, bio, followers_count, status, created_at) FROM '/data/authors.csv' DELIMITER ',' CSV HEADER
\copy genres (id, name, description) FROM '/data/genres.csv' DELIMITER ',' CSV HEADER
\copy platforms (id, name, manufacturer, release_year, description) FROM '/data/platforms.csv' DELIMITER ',' CSV HEADER
\copy games (id, title, description, release_date, developer) FROM '/data/games.csv' DELIMITER ',' CSV HEADER
\copy game_genres (id, game_id, genre_id, priority) FROM '/data/game_genres.csv' DELIMITER ',' CSV HEADER
\copy game_platforms (id, game_id, platform_id, release_date, region) FROM '/data/game_platforms.csv' DELIMITER ',' CSV HEADER
\copy content_items (id, type, author_id, created_at) FROM '/data/content_items.csv' DELIMITER ',' CSV HEADER
\copy articles (id, content_item_id, title, content, status, views, published_at) FROM '/data/articles.csv' DELIMITER ',' CSV HEADER
\copy videos (id, content_item_id, title, url, duration_seconds, views, published_at) FROM '/data/videos.csv' DELIMITER ',' CSV HEADER
\copy reviews (id, user_id, game_id, rating, text, created_at, is_approved) FROM '/data/reviews.csv' DELIMITER ',' CSV HEADER
\copy comments (id, user_id, content_item_id, text, created_at) FROM '/data/comments.csv' DELIMITER ',' CSV HEADER
\copy subscriptions (id, user_id, author_id, created_at) FROM '/data/subscriptions.csv' DELIMITER ',' CSV HEADER

-- Корректировка последовательностей
DO $$
DECLARE
    tbl TEXT;
    seq_name TEXT;
    max_id BIGINT;
    load_order TEXT[] := ARRAY[
        'users','authors','genres','platforms','games',
        'game_genres','game_platforms','content_items',
        'articles','videos','reviews','comments','subscriptions'
    ];
BEGIN
    FOREACH tbl IN ARRAY load_order LOOP
        seq_name := pg_get_serial_sequence('startgame.' || quote_ident(tbl), 'id');
        IF seq_name IS NOT NULL THEN
            EXECUTE format('SELECT COALESCE(MAX(id), 1) FROM startgame.%I', tbl) INTO max_id;
            PERFORM setval(seq_name, max_id, true);
            RAISE NOTICE 'Последовательность для % обновлена до %', tbl, max_id;
        END IF;
    END LOOP;
END $$;

-- Пересчёт статистики для всех игр
DO $$
DECLARE
    game_rec RECORD;
BEGIN
    RAISE NOTICE 'Пересчёт статистики игр...';

    -- Для игр с одобренными отзывами
    FOR game_rec IN SELECT DISTINCT game_id FROM startgame.reviews WHERE is_approved LOOP
        PERFORM startgame.fn_recalc_game_stats(game_rec.game_id);
    END LOOP;

    -- Для игр без записей в game_stats (включая без отзывов)
    FOR game_rec IN
        SELECT g.id AS game_id
        FROM startgame.games g
        LEFT JOIN startgame.game_stats gs ON gs.game_id = g.id
        WHERE gs.game_id IS NULL
    LOOP
        PERFORM startgame.fn_recalc_game_stats(game_rec.game_id);
    END LOOP;

    RAISE NOTICE 'Пересчёт статистики завершён';
END $$;

RAISE NOTICE 'Батчевая загрузка данных полностью завершена!';