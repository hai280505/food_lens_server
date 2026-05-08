-- ============================================================
-- FOOD RECOGNITION APP - MySQL Database Schema
-- ============================================================

CREATE DATABASE IF NOT EXISTS food_recognition
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE food_recognition;

-- ============================================================
-- 1. USERS
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
  id            CHAR(36)      NOT NULL DEFAULT (UUID()),
  full_name     VARCHAR(100)  NOT NULL,
  email         VARCHAR(255)  NOT NULL,
  password_hash VARCHAR(255)  NOT NULL,
  avatar_url    VARCHAR(500)  NULL,
  created_at    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 2. USER_PROFILES
-- ============================================================
CREATE TABLE IF NOT EXISTS user_profiles (
  id             CHAR(36)      NOT NULL DEFAULT (UUID()),
  user_id        CHAR(36)      NOT NULL,
  weight_kg      FLOAT         NULL,
  height_cm      FLOAT         NULL,
  age            INT UNSIGNED  NULL,
  gender         ENUM('male','female','other') NULL,
  activity_level ENUM('sedentary','lightly_active','moderately_active','very_active','extra_active') NULL,
  tdee_calories  FLOAT         NULL,
  goal           ENUM('lose_weight','maintain','gain_weight') NULL,
  updated_at     TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_user_profiles_user_id (user_id),
  CONSTRAINT fk_user_profiles_user
    FOREIGN KEY (user_id) REFERENCES users (id)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 3. FOOD_CATEGORIES
-- ============================================================
CREATE TABLE IF NOT EXISTS food_categories (
  id       CHAR(36)     NOT NULL DEFAULT (UUID()),
  name     VARCHAR(100) NOT NULL,
  name_vi  VARCHAR(100) NOT NULL,
  icon_url VARCHAR(500) NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_food_categories_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 4. FOODS
-- ============================================================
CREATE TABLE IF NOT EXISTS foods (
  id                CHAR(36)      NOT NULL DEFAULT (UUID()),
  category_id       CHAR(36)      NOT NULL,
  name              VARCHAR(200)  NOT NULL,
  name_vi           VARCHAR(200)  NULL,
  calories_per_100g FLOAT         NOT NULL DEFAULT 0,
  protein_g         FLOAT         NOT NULL DEFAULT 0,
  carbs_g           FLOAT         NOT NULL DEFAULT 0,
  fat_g             FLOAT         NOT NULL DEFAULT 0,
  fiber_g           FLOAT         NOT NULL DEFAULT 0,
  sodium_mg         FLOAT         NOT NULL DEFAULT 0,
  image_url         VARCHAR(500)  NULL,
  is_vietnamese     TINYINT(1)    NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  INDEX idx_foods_category (category_id),
  INDEX idx_foods_is_vietnamese (is_vietnamese),
  CONSTRAINT fk_foods_category
    FOREIGN KEY (category_id) REFERENCES food_categories (id)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 5. SCAN_HISTORY
-- ============================================================
CREATE TABLE IF NOT EXISTS scan_history (
  id               CHAR(36)                                          NOT NULL DEFAULT (UUID()),
  user_id          CHAR(36)                                          NOT NULL,
  food_id          CHAR(36)                                          NOT NULL,
  image_url        VARCHAR(500)                                      NULL,
  portion_grams    FLOAT                                             NOT NULL DEFAULT 100,
  total_calories   FLOAT                                             NOT NULL DEFAULT 0,
  confidence_score FLOAT                                             NULL COMMENT '0.0 - 1.0',
  meal_type        ENUM('breakfast','lunch','dinner','snack','other') NOT NULL DEFAULT 'other',
  eaten_date       DATE                                              NOT NULL,
  eaten_time       TIME                                              NULL,
  created_at       TIMESTAMP                                         NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  INDEX idx_scan_history_user      (user_id),
  INDEX idx_scan_history_food      (food_id),
  INDEX idx_scan_history_date      (eaten_date),
  INDEX idx_scan_history_user_date (user_id, eaten_date),
  CONSTRAINT fk_scan_history_user
    FOREIGN KEY (user_id) REFERENCES users (id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_scan_history_food
    FOREIGN KEY (food_id) REFERENCES foods (id)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 6. DAILY_NUTRITION_LOG
-- ============================================================
CREATE TABLE IF NOT EXISTS daily_nutrition_log (
  id              CHAR(36)  NOT NULL DEFAULT (UUID()),
  user_id         CHAR(36)  NOT NULL,
  log_date        DATE      NOT NULL,
  total_calories  FLOAT     NOT NULL DEFAULT 0,
  total_protein_g FLOAT     NOT NULL DEFAULT 0,
  total_carbs_g   FLOAT     NOT NULL DEFAULT 0,
  total_fat_g     FLOAT     NOT NULL DEFAULT 0,
  calorie_goal    FLOAT     NULL,
  updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_daily_log_user_date (user_id, log_date),
  INDEX idx_daily_log_date (log_date),
  CONSTRAINT fk_daily_log_user
    FOREIGN KEY (user_id) REFERENCES users (id)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 7. NUTRITION_RECOMMENDATIONS
-- ============================================================
CREATE TABLE IF NOT EXISTS nutrition_recommendations (
  id                  CHAR(36)     NOT NULL DEFAULT (UUID()),
  user_id             CHAR(36)     NOT NULL,
  title               VARCHAR(200) NOT NULL,
  description         TEXT         NULL,
  recommendation_type VARCHAR(50)  NOT NULL,
  target_calories     FLOAT        NULL,
  is_active           TINYINT(1)   NOT NULL DEFAULT 1,
  created_at          TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  INDEX idx_recommendations_user        (user_id),
  INDEX idx_recommendations_user_active (user_id, is_active),
  CONSTRAINT fk_recommendations_user
    FOREIGN KEY (user_id) REFERENCES users (id)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 8. AI_MODEL_LOGS
-- ============================================================
CREATE TABLE IF NOT EXISTS ai_model_logs (
  id                CHAR(36)     NOT NULL DEFAULT (UUID()),
  scan_id           CHAR(36)     NOT NULL,
  model_version     VARCHAR(50)  NOT NULL,
  top_predictions   JSON         NULL COMMENT 'Array of {label, confidence} objects',
  inference_time_ms FLOAT        NULL,
  created_at        TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_ai_logs_scan (scan_id),
  CONSTRAINT fk_ai_logs_scan
    FOREIGN KEY (scan_id) REFERENCES scan_history (id)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- VIEWS
-- ============================================================

CREATE OR REPLACE VIEW v_daily_summary AS
SELECT
  u.id                     AS user_id,
  u.full_name,
  dnl.log_date,
  dnl.total_calories,
  dnl.total_protein_g,
  dnl.total_carbs_g,
  dnl.total_fat_g,
  dnl.calorie_goal,
  ROUND(dnl.total_calories / NULLIF(dnl.calorie_goal, 0) * 100, 1) AS calorie_pct
FROM users u
JOIN daily_nutrition_log dnl ON dnl.user_id = u.id;

CREATE OR REPLACE VIEW v_scan_details AS
SELECT
  sh.id              AS scan_id,
  sh.user_id,
  sh.eaten_date,
  sh.eaten_time,
  sh.meal_type,
  sh.portion_grams,
  sh.total_calories,
  sh.confidence_score,
  f.name             AS food_name,
  f.name_vi          AS food_name_vi,
  fc.name            AS category_name,
  fc.name_vi         AS category_name_vi,
  aml.model_version,
  aml.inference_time_ms
FROM scan_history sh
JOIN foods          f   ON f.id   = sh.food_id
JOIN food_categories fc ON fc.id  = f.category_id
LEFT JOIN ai_model_logs aml ON aml.scan_id = sh.id;

-- ============================================================
-- SEED DATA
-- ============================================================

INSERT INTO food_categories (id, name, name_vi, icon_url) VALUES
  (UUID(), 'Rice & Noodles',  'Com & Mi',         NULL),
  (UUID(), 'Vegetables',      'Rau cu',            NULL),
  (UUID(), 'Meat & Seafood',  'Thit & Hai san',    NULL),
  (UUID(), 'Fruits',          'Trai cay',          NULL),
  (UUID(), 'Beverages',       'Do uong',           NULL),
  (UUID(), 'Snacks & Sweets', 'Do an vat & Banh',  NULL);
