

CREATE TABLE IF NOT EXISTS complaints (
    id BIGSERIAL PRIMARY KEY,

    tracking_id VARCHAR(30) UNIQUE NOT NULL,

    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,

    category VARCHAR(100),
    priority VARCHAR(20),
    department VARCHAR(100),
    ai_summary TEXT,

    location VARCHAR(255),
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,

    image_url TEXT,

    status VARCHAR(30) DEFAULT 'Reported'
        CHECK (
            status IN (
                'Reported',
                'Under Review',
                'In Progress',
                'Resolved'
            )
        ),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE IF NOT EXISTS complaint_status_history (
    id BIGSERIAL PRIMARY KEY,

    complaint_id BIGINT NOT NULL
        REFERENCES complaints(id) ON DELETE CASCADE,

    old_status VARCHAR(30),
    new_status VARCHAR(30) NOT NULL,

    updated_by VARCHAR(100),
    remarks TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE INDEX IF NOT EXISTS idx_complaints_tracking
ON complaints(tracking_id);

CREATE INDEX IF NOT EXISTS idx_complaints_category
ON complaints(category);

CREATE INDEX IF NOT EXISTS idx_complaints_status
ON complaints(status);

CREATE INDEX IF NOT EXISTS idx_complaints_created
ON complaints(created_at);
