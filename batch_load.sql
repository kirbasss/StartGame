DO $$
DECLARE
    data_path TEXT := '/data/';
    verbose_mode   BOOLEAN := true;  -- true = все выводить, false = только ошибки

    -- Порядок загрузки
    load_order TEXT[] := ARRAY[
        'users', 'authors', 'genres', 'platforms', 'games',
        'game_genres', 'game_platforms', 'content_items',
        'articles', 'videos', 'reviews', 'comments', 'subscriptions'
    ];

    tbl TEXT;
    full_path TEXT;
    copy_sql TEXT;

	game_rec RECORD;
BEGIN
    IF verbose_mode THEN
        RAISE NOTICE 'Начало батчевой загрузки из папки: %', data_path;
    END IF;

    FOREACH tbl IN ARRAY load_order LOOP
        full_path := data_path || tbl || '.csv';

        copy_sql := format($f$
            COPY startgame.%I (
                %s
            ) FROM %L DELIMITER ',' CSV HEADER
        $f$,
            tbl,
            CASE tbl
                WHEN 'users' THEN 'id, username, email, password_hash, role, created_at, is_blocked'
                WHEN 'authors' THEN 'id, user_id, bio, followers_count, status, created_at'
                WHEN 'genres' THEN 'id, name, description'
                WHEN 'platforms' THEN 'id, name, manufacturer, release_year, description'
                WHEN 'games' THEN 'id, title, description, release_date, developer'
                WHEN 'game_genres' THEN 'id, game_id, genre_id, priority'
                WHEN 'game_platforms' THEN 'id, game_id, platform_id, release_date, region'
                WHEN 'content_items' THEN 'id, type, author_id, created_at'
                WHEN 'articles' THEN 'id, content_item_id, title, content, status, views, published_at'
                WHEN 'videos' THEN 'id, content_item_id, title, url, duration_seconds, views, published_at'
                WHEN 'reviews' THEN 'id, user_id, game_id, rating, text, created_at, is_approved'
                WHEN 'comments' THEN 'id, user_id, content_item_id, text, created_at'
                WHEN 'subscriptions' THEN 'id, user_id, author_id, created_at'
                ELSE ''
            END,
            full_path
        );

        BEGIN
            EXECUTE copy_sql;
            IF verbose_mode THEN
                RAISE NOTICE 'Успешно загружена таблица: % (%)', tbl, full_path;
            END IF;
        EXCEPTION WHEN OTHERS THEN
            RAISE NOTICE 'ОШИБКА при загрузке таблицы % (%): %', tbl, full_path, SQLERRM;
        END;
    END LOOP;

    IF verbose_mode THEN
        RAISE NOTICE 'Загрузка данных завершена. Корректировка последовательностей...';
    END IF;

    -- Корректировка sequence с использованием динамического SQL
    FOREACH tbl IN ARRAY load_order LOOP
        DECLARE
            seq_name TEXT;
            max_id BIGINT;
        BEGIN
            -- Получаем имя sequence
            SELECT pg_get_serial_sequence('startgame.' || quote_ident(tbl), 'id') INTO seq_name;

            IF seq_name IS NOT NULL THEN
                -- Получаем максимальный id
                EXECUTE format('SELECT COALESCE(MAX(id), 1) FROM startgame.%I', tbl) INTO max_id;

                -- Устанавливаем значение sequence
                PERFORM setval(seq_name, max_id, true);

                IF verbose_mode THEN
                    RAISE NOTICE 'Последовательность для таблицы % обновлена (seq: %, значение: %)', tbl, seq_name, max_id;
                END IF;
            ELSE
                IF verbose_mode THEN
                    RAISE NOTICE 'У таблицы % нет sequence для id — пропуск', tbl;
                END IF;
            END IF;
        EXCEPTION WHEN OTHERS THEN
            RAISE NOTICE 'Не удалось обновить sequence для таблицы %: %', tbl, SQLERRM;
        END;
    END LOOP;

	IF verbose_mode THEN
        RAISE NOTICE 'Пересчёт статистики игр (game_stats)...';
    END IF;

    FOR game_rec IN
        SELECT DISTINCT game_id
        FROM startgame.reviews
        WHERE is_approved = true
    LOOP
        PERFORM startgame.fn_recalc_game_stats(game_rec.game_id);
    END LOOP;

    IF verbose_mode THEN
        RAISE NOTICE 'Батчевая загрузка полностью завершена!';
    END IF;
END$$;