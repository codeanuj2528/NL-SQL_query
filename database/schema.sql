-- ClearQuote Database Schema
-- PostgreSQL DDL for vehicle damage assessment system

-- ============================================
-- Table 1: Vehicle Cards
-- ============================================
CREATE TABLE IF NOT EXISTS vehicle_cards (
    card_id SERIAL PRIMARY KEY,
    vehicle_type VARCHAR(20) NOT NULL CHECK (vehicle_type IN ('Car', 'SUV')),
    manufacturer VARCHAR(50) NOT NULL,
    model VARCHAR(50) NOT NULL,
    manufacture_year INTEGER NOT NULL CHECK (manufacture_year >= 1990 AND manufacture_year <= 2030),
    created_at DATE NOT NULL DEFAULT CURRENT_DATE
);

-- Index for common queries
CREATE INDEX IF NOT EXISTS idx_vehicle_manufacturer ON vehicle_cards(manufacturer);
CREATE INDEX IF NOT EXISTS idx_vehicle_model ON vehicle_cards(model);
CREATE INDEX IF NOT EXISTS idx_vehicle_type ON vehicle_cards(vehicle_type);

-- ============================================
-- Table 2: Damage Detections
-- ============================================
CREATE TABLE IF NOT EXISTS damage_detections (
    damage_id SERIAL PRIMARY KEY,
    card_id INTEGER NOT NULL REFERENCES vehicle_cards(card_id) ON DELETE CASCADE,
    panel_name VARCHAR(30) NOT NULL CHECK (panel_name IN ('front_bumper', 'rear_bumper', 'door_left', 'door_right', 'bonnet')),
    damage_type VARCHAR(20) NOT NULL CHECK (damage_type IN ('dent', 'scratch', 'crack')),
    severity VARCHAR(20) NOT NULL CHECK (severity IN ('minor', 'moderate', 'severe')),
    confidence DECIMAL(3,2) NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    detected_at DATE NOT NULL DEFAULT CURRENT_DATE
);

-- Index for damage analysis queries
CREATE INDEX IF NOT EXISTS idx_damage_card ON damage_detections(card_id);
CREATE INDEX IF NOT EXISTS idx_damage_panel ON damage_detections(panel_name);
CREATE INDEX IF NOT EXISTS idx_damage_severity ON damage_detections(severity);
CREATE INDEX IF NOT EXISTS idx_damage_date ON damage_detections(detected_at);

-- ============================================
-- Table 3: Repairs
-- ============================================
CREATE TABLE IF NOT EXISTS repairs (
    repair_id SERIAL PRIMARY KEY,
    card_id INTEGER NOT NULL REFERENCES vehicle_cards(card_id) ON DELETE CASCADE,
    panel_name VARCHAR(30) NOT NULL CHECK (panel_name IN ('front_bumper', 'rear_bumper', 'door_left', 'door_right', 'bonnet')),
    repair_action VARCHAR(20) NOT NULL CHECK (repair_action IN ('repair', 'replace', 'paint')),
    repair_cost DECIMAL(10,2) NOT NULL CHECK (repair_cost >= 0),
    approved BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATE NOT NULL DEFAULT CURRENT_DATE
);

-- Index for repair cost analysis
CREATE INDEX IF NOT EXISTS idx_repair_card ON repairs(card_id);
CREATE INDEX IF NOT EXISTS idx_repair_panel ON repairs(panel_name);
CREATE INDEX IF NOT EXISTS idx_repair_approved ON repairs(approved);
CREATE INDEX IF NOT EXISTS idx_repair_date ON repairs(created_at);

-- ============================================
-- Table 4: Quotes
-- ============================================
CREATE TABLE IF NOT EXISTS quotes (
    quote_id SERIAL PRIMARY KEY,
    card_id INTEGER NOT NULL REFERENCES vehicle_cards(card_id) ON DELETE CASCADE,
    total_estimated_cost DECIMAL(12,2) NOT NULL CHECK (total_estimated_cost >= 0),
    currency VARCHAR(10) NOT NULL DEFAULT 'INR',
    generated_at DATE NOT NULL DEFAULT CURRENT_DATE
);

-- Index for quote analysis
CREATE INDEX IF NOT EXISTS idx_quote_card ON quotes(card_id);
CREATE INDEX IF NOT EXISTS idx_quote_date ON quotes(generated_at);

-- ============================================
-- Useful Views for Common Queries
-- ============================================

-- View: Complete vehicle damage and repair summary
CREATE OR REPLACE VIEW vehicle_summary AS
SELECT 
    vc.card_id,
    vc.vehicle_type,
    vc.manufacturer,
    vc.model,
    vc.manufacture_year,
    COUNT(DISTINCT dd.damage_id) as total_damages,
    COUNT(DISTINCT r.repair_id) as total_repairs,
    COALESCE(SUM(r.repair_cost), 0) as total_repair_cost,
    q.total_estimated_cost as quote_amount
FROM vehicle_cards vc
LEFT JOIN damage_detections dd ON vc.card_id = dd.card_id
LEFT JOIN repairs r ON vc.card_id = r.card_id
LEFT JOIN quotes q ON vc.card_id = q.card_id
GROUP BY vc.card_id, vc.vehicle_type, vc.manufacturer, vc.model, 
         vc.manufacture_year, q.total_estimated_cost;
