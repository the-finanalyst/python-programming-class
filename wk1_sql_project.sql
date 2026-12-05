CREATE DATABASE humanitarian_program;

USE humanitarian_program;

CREATE TABLE beneficiary_partner_data (
	PartnerID INT PRIMARY KEY,
    Partner VARCHAR(30),
    Village VARCHAR(30),
    Beneficiaries INT,
    BeneficiaryType VARCHAR(30),
    
    FOREIGN KEY (Village) REFERENCES village_locations(Village)
    ON DELETE CASCADE
);

INSERT INTO beneficiary_partner_data
(PartnerID, Partner, Village, Beneficiaries, BeneficiaryType)
VALUES
(1, 'World Vision', 'Dharkenley', 1200, 'Individuals'),
(2, 'World Vision', 'Bulo-Kahin', 350, 'Households'),
(3, 'CARE', 'Dharkenley', 800, 'Individuals'),
(4, 'CARE', 'Hilo Kelyo', 250, 'Households'),
(5, 'IRC', 'Xubow', 1500, 'Individuals'),
(6, 'IRC', 'Xiintooy', 300, 'Households'),
(7, 'World Vision', 'Dhagax Jebis', 900, 'Individuals'),
(8, 'CARE', 'Filtare', 450, 'Households'),
(9, 'IRC', 'Howl-Wadaag', 1100, 'Individuals'),
(10, 'World Vision', 'Balcad', 700, 'Households'),
(11, 'CARE', 'Mareeray', 600, 'Individuals'),
(12, 'IRC', 'Kulmis', 400, 'Households'),
(13, 'World Vision', 'Sabuun', 1000, 'Individuals'),
(14, 'CARE', 'Bayaxaw', 500, 'Households'),
(15, 'IRC', 'Bayaxawo', 1300, 'Individuals'),
(16, 'World Vision', 'Dharkenley', 700, 'Households'),
(17, 'CARE', 'Bulo-Kahin', 550, 'Individuals'),
(18, 'IRC', 'Hilo Kelyo', 900, 'Individuals');   

CREATE TABLE village_locations (
	VillageID INT PRIMARY KEY,
    Village VARCHAR(30) UNIQUE,
    Latitude VARCHAR(30),
    Longitude VARCHAR(30),
    TotalPopulation INTEGER
    );
    
INSERT INTO village_locations
(VillageID, Village, Latitude, Longitude, TotalPopulation)
VALUES
(1, 'Dharkenley', '2.0469', '45.3182', 5000),
(2, 'Bulo-Kahin', '2.0560', '45.3250', 4200),
(3, 'Hilo Kelyo', '2.0650', '45.3300', 3800),
(4, 'Xubow', '2.1000', '45.3500', 6000),
(5, 'Xiintooy', '2.1100', '45.3600', 4500),
(6, 'Dhagax Jebis', '2.1200', '45.3700', 5200),
(7, 'Filtare', '2.1300', '45.3800', 3900),
(8, 'Howl-Wadaag', '2.1400', '45.3900', 4700),
(9, 'Balcad', '2.1500', '45.4000', 5500),
(10, 'Mareeray', '2.1600', '45.4100', 4300),
(11, 'Kulmis', '2.1700', '45.4200', 6058),
(12, 'Sabuun', '2.1800', '45.4300', 5100),
(13, 'Bayaxaw', '2.1900', '45.4400', 3600),
(14, 'Bayaxawo', '2.2000', '45.4500', 4000);
    
CREATE TABLE jurisdiction_hierarchy (
	ID INT PRIMARY KEY,
    Name VARCHAR(50),
    Type VARCHAR(20),
    ParentID INT NULL,
    
FOREIGN KEY (ParentID) REFERENCES jurisdiction_hierarchy(ID)
);

INSERT INTO jurisdiction_hierarchy
(ID, Name, Type, ParentID)
VALUES
(1, 'Middle Shabelle', 'Region', NULL),
(2, 'Hiraan', 'Region', NULL),

(3, 'Balcad', 'District', 1),
(4, 'Jowhar', 'District', 1),
(5, 'Beledweyn', 'District', 2),

(6, 'Dharkenley', 'Village', 3),
(7, 'Bulo-Kahin', 'Village', 3),
(8, 'Hilo Kelyo', 'Village', 3),

(9, 'Xubow', 'Village', 4),
(10, 'Xiintooy', 'Village', 4),
(11, 'Dhagax Jebis', 'Village', 4),
(12, 'Filtare', 'Village', 4),
(13, 'Howl-Wadaag', 'Village', 4),
(14, 'Balcad', 'Village', 4),
(15, 'Mareeray', 'Village', 4),
(16, 'Kulmis', 'Village', 4),
(17, 'Sabuun', 'Village', 4),
(18, 'Bayaxaw', 'Village', 4),
(19, 'Bayaxawo', 'Village', 4);
 
 
## Task 1: Write queries to:
# Display all records from each table.
SELECT * FROM beneficiary_partner_data;
SELECT * FROM village_locations;
SELECT * FROM jurisdiction_hierarchy;

# Display the partner, village, and beneficiaries.
SELECT Partner, Village, Beneficiaries 
FROM beneficiary_partner_data;

# Find villages with a population greater than 4,500.
SELECT * FROM village_locations
WHERE TotalPopulation > 4500;

# Find records where the beneficiary type is Households  
SELECT * FROM beneficiary_partner_data
WHERE BeneficiaryType = "Households";

 
 
 ## Task 2: Convert Beneficiary Counts
# Households represent an estimated 6 individuals per household.
# Using CASE WHEN, create a column called individual_beneficiaries
SELECT BeneficiaryType, 
		CASE
			WHEN BeneficiaryType = "Households" THEN Beneficiaries * 6
            ELSE Beneficiaries
		END AS IndividualBeneficiaries
FROM beneficiary_partner_data;


## Task 3: For each partner, calculate:
# Total individual beneficiaries, Order the results by total beneficiaries from highest to lowest.
SELECT SUM(Beneficiaries) AS TotalIndividualBeneficiaries
FROM beneficiary_partner_data
WHERE BeneficiaryType = "Individuals"
ORDER BY Beneficiaries DESC;

# Number of distinct villages served
SELECT COUNT(DISTINCT Village) AS TotalVillages
FROM village_locations;

# Average individual beneficiaries per record
SELECT AVG(Beneficiaries) AS AverageIndividualBeneficiaries
FROM beneficiary_partner_data
WHERE BeneficiaryType = "Individuals"
GROUP BY Partner;


## Task 4: Join beneficiary_partner_data with village_locations.
# Display: Partner, Village, Individual beneficiaries, Village population

SELECT 
b.Partner,
b.Village,
b.Beneficiaries,
v.TotalPopulation
FROM beneficiary_partner_data b
JOIN village_locations v
ON b.Village = v.Village
WHERE b.BeneficiaryType = "Individuals";

# Calculate: Coverage (%) =
# Individual Beneficiaries / Village Population × 100

WITH TotalIndividualBeneficiaries AS (
SELECT SUM(Beneficiaries) AS TotalIndividualBeneficiaries
FROM beneficiary_partner_data
WHERE BeneficiaryType = "Individuals")

SELECT * FROM TotalIndividualBeneficiaries;

SELECT 
    v.Village,
    SUM(
        CASE 
            WHEN b.BeneficiaryType = 'Households' THEN b.Beneficiaries * 6
            ELSE b.Beneficiaries 
        END
    ) AS TotalIndividualBeneficiaries,
    v.TotalPopulation,
    (SUM(
        CASE 
            WHEN b.BeneficiaryType = 'Households' THEN b.Beneficiaries * 6
            ELSE b.Beneficiaries 
        END
    ) * 100.0) / v.TotalPopulation AS Percentage
FROM beneficiary_partner_data b
JOIN village_locations v
    ON b.Village = v.Village
GROUP BY v.Village, v.TotalPopulation;


## Task 5: Use jurisdiction_hierarchy to identify the district associated with each village.
# Display: Partner, Village, District, Individual beneficiaries
 SELECT
 b.Partner,
 b.BeneficiaryType,
 b.Village,
 b.Beneficiaries,
 j.Type
 FROM beneficiary_partner_data b
 JOIN village_locations V 
	ON b.Village = v.Village
 JOIN jurisdiction_hierarchy j
	ON v.Village = j.Name
 WHERE BeneficiaryType = "Individuals";   


## Task 6: Identify villages served by more than one partner.
# Display: Village, Number of distinct partners
 SELECT  Village, COUNT(DISTINCT Partner) AS PartnerCount
 FROM beneficiary_partner_data
 GROUP BY Village
 HAVING COUNT(DISTINCT Partner) > 1;
 
 
 ## Task 7: Create Summary Tables
# Create a table called Partner_summary containing:
# Partner, Total beneficiaries, Villages served, Average beneficiaries
 
CREATE TABLE PartnerSummary AS
SELECT 
    Partner,
    SUM(Beneficiaries) AS Total_Beneficiaries,
    COUNT(DISTINCT Village) AS Villages_Served,
    ROUND(AVG(Beneficiaries), 2) AS Average_Beneficiaries
FROM 
    beneficiary_partner_data
WHERE 
    BeneficiaryType = 'Individuals'
GROUP BY 
    Partner
ORDER BY 
    Total_Beneficiaries DESC;
 
 # Create another table called District_summary containing:
# District, Total individual beneficiaries, Number of villages served

CREATE TABLE DistrictSummary AS
SELECT 
    j.Name AS District,
    SUM(CASE WHEN b.BeneficiaryType = 'Individuals' THEN b.Beneficiaries ELSE 0 END) AS Total_Individual_Beneficiaries,
    COUNT(DISTINCT b.Village) AS Number_Of_Villages_Served
FROM 
    jurisdiction_hierarchy j
JOIN 
    jurisdiction_hierarchy v ON j.ID = v.ParentID AND v.Type = 'Village'
JOIN 
    beneficiary_partner_data b ON v.Name = b.Village
WHERE 
    j.Type = 'District'
GROUP BY 
    j.Name
ORDER BY 
    Total_Individual_Beneficiaries DESC;

 SELECT * FROM DistrictSummary;
 SELECT * FROM PartnerSummary;   
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    