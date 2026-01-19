ALTER TABLE your_table_name
DROP FOREIGN KEY imyanya_common_district_city_id_dd8378be_fk_imyanya_common_city_id;

ALTER TABLE your_table_name
ADD CONSTRAINT fk_district_city_id FOREIGN KEY (district_city_id) REFERENCES common_city(id);

ALTER TABLE your_table_name
DROP INDEX imyanya_common_district_city_id_dd8378be_unique;

ALTER TABLE your_table_name
ADD CONSTRAINT uq_district_city_id UNIQUE (district_city_id);
