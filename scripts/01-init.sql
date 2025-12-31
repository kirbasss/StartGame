DROP SCHEMA IF EXISTS startgame CASCADE;
CREATE SCHEMA startgame;
SET search_path TO startgame;

-- =========================================
-- ENUM-типы (в схеме startgame)
-- =========================================

CREATE TYPE startgame.user_role_enum AS ENUM ('user', 'admin', 'moderator');
CREATE TYPE startgame.author_status_enum AS ENUM ('active', 'former');
CREATE TYPE startgame.article_status_enum AS ENUM ('draft', 'published');
CREATE TYPE startgame.audit_action_enum AS ENUM ('INSERT', 'UPDATE', 'DELETE');
CREATE TYPE startgame.content_type_enum AS ENUM ('article', 'video');

-- =========================================
-- Таблицы (все в схеме startgame)
-- =========================================

CREATE TABLE startgame.users (
    id            BIGSERIAL PRIMARY KEY,
    username      VARCHAR(100) NOT NULL UNIQUE,
    email         VARCHAR(200) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role          startgame.user_role_enum NOT NULL DEFAULT 'user',
    created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_blocked    BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE startgame.authors (
    id              BIGSERIAL PRIMARY KEY,
    user_id         BIGINT NOT NULL UNIQUE,
    bio             TEXT,
    followers_count INTEGER NOT NULL DEFAULT 0 CHECK (followers_count >= 0),
    status          startgame.author_status_enum NOT NULL,
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_authors_user
        FOREIGN KEY (user_id) REFERENCES startgame.users(id) ON DELETE CASCADE
);

CREATE TABLE startgame.subscriptions (
    id         BIGSERIAL PRIMARY KEY,
    user_id    BIGINT NOT NULL,
    author_id  BIGINT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_subscriptions_user
        FOREIGN KEY (user_id) REFERENCES startgame.users(id) ON DELETE CASCADE,
    CONSTRAINT fk_subscriptions_author
        FOREIGN KEY (author_id) REFERENCES startgame.authors(id) ON DELETE CASCADE,
    CONSTRAINT uq_subscription UNIQUE (user_id, author_id)
);

CREATE TABLE startgame.games (
    id           BIGSERIAL PRIMARY KEY,
    title        VARCHAR(200) NOT NULL UNIQUE,
    description  TEXT,
    release_date DATE,
    developer    VARCHAR(200)
);

CREATE TABLE startgame.genres (
    id          BIGSERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);

CREATE TABLE startgame.game_genres (
    id       BIGSERIAL PRIMARY KEY,
    game_id  BIGINT NOT NULL,
    genre_id BIGINT NOT NULL,
    priority INTEGER NOT NULL DEFAULT 0 CHECK (priority >= 0),

    CONSTRAINT fk_game_genres_game
        FOREIGN KEY (game_id) REFERENCES startgame.games(id) ON DELETE CASCADE,
    CONSTRAINT fk_game_genres_genre
        FOREIGN KEY (genre_id) REFERENCES startgame.genres(id) ON DELETE CASCADE,
    CONSTRAINT uq_game_genre UNIQUE (game_id, genre_id)
);

CREATE TABLE startgame.platforms (
    id           BIGSERIAL PRIMARY KEY,
    name         VARCHAR(100) NOT NULL UNIQUE,
    manufacturer VARCHAR(100),
    release_year INTEGER CHECK (release_year >= 1970),
    description  TEXT
);

CREATE TABLE startgame.game_platforms (
    id           BIGSERIAL PRIMARY KEY,
    game_id      BIGINT NOT NULL,
    platform_id  BIGINT NOT NULL,
    release_date DATE,
    region       VARCHAR(100),

    CONSTRAINT fk_game_platforms_game
        FOREIGN KEY (game_id) REFERENCES startgame.games(id) ON DELETE CASCADE,
    CONSTRAINT fk_game_platforms_platform
        FOREIGN KEY (platform_id) REFERENCES startgame.platforms(id) ON DELETE CASCADE,
    CONSTRAINT uq_game_platform UNIQUE (game_id, platform_id)
);

CREATE TABLE startgame.reviews (
    id          BIGSERIAL PRIMARY KEY,
    user_id     BIGINT NOT NULL,
    game_id     BIGINT NOT NULL,
    rating      INTEGER NOT NULL CHECK (rating BETWEEN 0 AND 10),
    text        TEXT,
    created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_approved BOOLEAN NOT NULL DEFAULT FALSE,

    CONSTRAINT fk_reviews_user
        FOREIGN KEY (user_id) REFERENCES startgame.users(id) ON DELETE CASCADE,
    CONSTRAINT fk_reviews_game
        FOREIGN KEY (game_id) REFERENCES startgame.games(id) ON DELETE CASCADE,
    CONSTRAINT uq_user_game_review UNIQUE (user_id, game_id)
);

CREATE TABLE startgame.content_items (
    id         BIGSERIAL PRIMARY KEY,
    type       startgame.content_type_enum NOT NULL,
    author_id  BIGINT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_content_author
        FOREIGN KEY (author_id) REFERENCES startgame.authors(id) ON DELETE CASCADE
);

CREATE TABLE startgame.articles (
    id              BIGSERIAL PRIMARY KEY,
    content_item_id BIGINT UNIQUE NOT NULL,
    title           VARCHAR(300) NOT NULL,
    content         TEXT,
    status          startgame.article_status_enum NOT NULL,
    views           INTEGER NOT NULL DEFAULT 0 CHECK (views >= 0),
    published_at    TIMESTAMP,

    CONSTRAINT fk_articles_content
        FOREIGN KEY (content_item_id) REFERENCES startgame.content_items(id) ON DELETE CASCADE
);

CREATE TABLE startgame.videos (
    id               BIGSERIAL PRIMARY KEY,
    content_item_id  BIGINT UNIQUE NOT NULL,
    title            VARCHAR(300) NOT NULL,
    url              TEXT NOT NULL,
    duration_seconds INTEGER CHECK (duration_seconds >= 0),
    views            INTEGER NOT NULL DEFAULT 0 CHECK (views >= 0),
    published_at     TIMESTAMP,

    CONSTRAINT fk_videos_content
        FOREIGN KEY (content_item_id) REFERENCES startgame.content_items(id) ON DELETE CASCADE
);

CREATE TABLE startgame.comments (
    id              BIGSERIAL PRIMARY KEY,
    user_id         BIGINT NOT NULL,
    content_item_id BIGINT NOT NULL,
    text            TEXT NOT NULL,
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_comments_user
        FOREIGN KEY (user_id) REFERENCES startgame.users(id) ON DELETE CASCADE,
    CONSTRAINT fk_comments_content
        FOREIGN KEY (content_item_id) REFERENCES startgame.content_items(id) ON DELETE CASCADE
);

CREATE TABLE startgame.audit_log (
    id          BIGSERIAL PRIMARY KEY,
    user_id     BIGINT,
    action_type startgame.audit_action_enum NOT NULL,
    table_name  VARCHAR(100) NOT NULL,
    record_id   BIGINT NOT NULL,
    action_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    old_value   JSONB,
    new_value   JSONB,

    CONSTRAINT fk_audit_user
        FOREIGN KEY (user_id) REFERENCES startgame.users(id) ON DELETE SET NULL
);

CREATE TABLE startgame.game_stats (
    game_id       BIGINT PRIMARY KEY REFERENCES startgame.games(id) ON DELETE CASCADE,
    reviews_count INTEGER NOT NULL DEFAULT 0 CHECK (reviews_count >= 0),
    avg_rating    NUMERIC(4,2)
);

-- =========================================
-- Функции и триггеры (с схемой)
-- =========================================

CREATE OR REPLACE FUNCTION startgame.fn_audit_log_trigger()
RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    v_user_id bigint := NULL;
    v_old jsonb := NULL;
    v_new jsonb := NULL;
    v_action startgame.audit_action_enum;
    v_record_id bigint := NULL;
BEGIN
    IF coalesce(current_setting('startgame.skip_audit', true), 'off') = 'on' THEN
        RETURN NULL;
    END IF;

    IF current_setting('startgame.current_user_id', true) IS NOT NULL THEN
        BEGIN
            v_user_id := current_setting('startgame.current_user_id')::bigint;
        EXCEPTION WHEN others THEN
            v_user_id := NULL;
        END;
    END IF;

    IF TG_OP = 'INSERT' THEN
        v_action := 'INSERT';
        v_new := to_jsonb(NEW);
        v_record_id := NEW.id;
    ELSIF TG_OP = 'UPDATE' THEN
        v_action := 'UPDATE';
        v_old := to_jsonb(OLD);
        v_new := to_jsonb(NEW);
        v_record_id := NEW.id;
    ELSIF TG_OP = 'DELETE' THEN
        v_action := 'DELETE';
        v_old := to_jsonb(OLD);
        v_record_id := OLD.id;
    END IF;

    INSERT INTO startgame.audit_log (user_id, action_type, table_name, record_id, action_time, old_value, new_value)
    VALUES (v_user_id, v_action, TG_TABLE_NAME, v_record_id, now(), v_old, v_new);

    RETURN NULL;
END;
$$;

-- Навешиваем триггеры аудита
DO $$
DECLARE
    t text;
    tables text[] := ARRAY[
        'users','authors','games','genres','platforms','game_genres','game_platforms',
        'reviews','articles','videos','comments','subscriptions'
    ];
BEGIN
    FOREACH t IN ARRAY tables LOOP
        EXECUTE format('
            DROP TRIGGER IF EXISTS trg_audit_%1$I ON startgame.%1$I;
            CREATE TRIGGER trg_audit_%1$I
            AFTER INSERT OR UPDATE OR DELETE ON startgame.%1$I
            FOR EACH ROW EXECUTE FUNCTION startgame.fn_audit_log_trigger();
        ', t);
    END LOOP;
END $$;

-- Функция пересчёта статистики
CREATE OR REPLACE FUNCTION startgame.fn_recalc_game_stats(p_game_id bigint)
RETURNS void LANGUAGE plpgsql AS $$
DECLARE
    v_count bigint;
    v_avg numeric;
BEGIN
    SELECT COUNT(*) FILTER (WHERE is_approved), AVG(rating)::numeric(4,2)
    INTO v_count, v_avg
    FROM startgame.reviews
    WHERE game_id = p_game_id;

    IF v_count = 0 THEN
        INSERT INTO startgame.game_stats(game_id, reviews_count, avg_rating)
        VALUES (p_game_id, 0, NULL)
        ON CONFLICT (game_id) DO UPDATE SET reviews_count = 0, avg_rating = NULL;
    ELSE
        INSERT INTO startgame.game_stats(game_id, reviews_count, avg_rating)
        VALUES (p_game_id, v_count, round(v_avg, 2))
        ON CONFLICT (game_id) DO UPDATE
        SET reviews_count = EXCLUDED.reviews_count, avg_rating = EXCLUDED.avg_rating;
    END IF;
END;
$$;

-- Триггер на reviews
CREATE OR REPLACE FUNCTION startgame.fn_reviews_maintain_game_stats()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'INSERT' OR TG_OP = 'UPDATE' THEN
        PERFORM startgame.fn_recalc_game_stats(NEW.game_id);
        IF TG_OP = 'UPDATE' AND OLD.game_id IS DISTINCT FROM NEW.game_id THEN
            PERFORM startgame.fn_recalc_game_stats(OLD.game_id);
        END IF;
    ELSIF TG_OP = 'DELETE' THEN
        PERFORM startgame.fn_recalc_game_stats(OLD.game_id);
    END IF;
    RETURN NULL;
END;
$$;

DROP TRIGGER IF EXISTS trg_reviews_stats ON startgame.reviews;
CREATE TRIGGER trg_reviews_stats
AFTER INSERT OR UPDATE OR DELETE ON startgame.reviews
FOR EACH ROW EXECUTE FUNCTION startgame.fn_reviews_maintain_game_stats();

-- Отчётные функции
CREATE OR REPLACE FUNCTION startgame.fn_top_games(p_limit integer DEFAULT 10)
RETURNS TABLE (
    rank bigint,
    game_id bigint,
    title varchar(200),
    avg_rating numeric(4,2),
    reviews_count integer
) LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY
    SELECT row_number() OVER (ORDER BY gs.avg_rating DESC NULLS LAST),
           g.id,
           g.title,
           gs.avg_rating,
           gs.reviews_count
    FROM startgame.games g
    JOIN startgame.game_stats gs ON gs.game_id = g.id
    ORDER BY gs.avg_rating DESC NULLS LAST
    LIMIT p_limit;
END;
$$;

CREATE OR REPLACE FUNCTION startgame.fn_subscriptions_report(p_limit int DEFAULT 50)
RETURNS TABLE (
    subscriber varchar(100),
    author varchar(100),
    subscribe_date timestamp
) LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY
    SELECT u.username, ua.username, s.created_at
    FROM startgame.subscriptions s
    JOIN startgame.users u ON u.id = s.user_id
    JOIN startgame.authors a ON a.id = s.author_id
    JOIN startgame.users ua ON ua.id = a.user_id
    ORDER BY s.created_at DESC
    LIMIT p_limit;
END;
$$;

-- Представления
CREATE OR REPLACE VIEW startgame.view_game_ratings AS
SELECT
    g.id AS game_id,
    g.title,
    gs.avg_rating,
    COALESCE(gs.reviews_count, 0) AS reviews_count
FROM startgame.games g
LEFT JOIN startgame.game_stats gs ON gs.game_id = g.id;

CREATE OR REPLACE VIEW startgame.view_author_activity AS
SELECT
    a.id AS author_id,
    u.username,
    COUNT(ar.id) AS articles_count,
    COUNT(v.id) AS videos_count,
    COALESCE(SUM(ar.views), 0) AS articles_views_sum,
    COALESCE(SUM(v.views), 0) AS videos_views_sum
FROM startgame.authors a
JOIN startgame.users u ON u.id = a.user_id
LEFT JOIN startgame.content_items ci ON ci.author_id = a.id
LEFT JOIN startgame.articles ar ON ar.content_item_id = ci.id
LEFT JOIN startgame.videos v ON v.content_item_id = ci.id
GROUP BY a.id, u.username;

CREATE OR REPLACE VIEW startgame.view_top_commented_content AS
SELECT
    ci.id AS content_item_id,
    ci.type AS content_type,
    COALESCE(a.title, v.title) AS title,
    COUNT(c.id) AS comments_count
FROM startgame.content_items ci
LEFT JOIN startgame.comments c ON c.content_item_id = ci.id
LEFT JOIN startgame.articles a ON a.content_item_id = ci.id
LEFT JOIN startgame.videos v ON v.content_item_id = ci.id
GROUP BY ci.id, ci.type, a.title, v.title;

-- Расширение и индексы
CREATE EXTENSION IF NOT EXISTS pg_trgm;

CREATE INDEX idx_users_username_trgm ON startgame.users USING gist (username gist_trgm_ops);
CREATE INDEX idx_users_email_trgm ON startgame.users USING gist (email gist_trgm_ops);
CREATE INDEX idx_games_title_trgm ON startgame.games USING gist (title gist_trgm_ops);
CREATE INDEX idx_articles_status_published_at ON startgame.articles (status, published_at DESC);
CREATE INDEX idx_comments_content_item_id_created_at ON startgame.comments (content_item_id, created_at DESC);
CREATE INDEX idx_game_stats_avg_rating ON startgame.game_stats (avg_rating DESC NULLS LAST);