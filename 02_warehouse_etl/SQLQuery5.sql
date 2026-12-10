USE olist_dw;
GO

-- 1. حذف الجداول بالترتيب الصحيح لتجنب تعارض Foreign Keys
IF OBJECT_ID('dbo.Fact_Orders', 'U') IS NOT NULL DROP TABLE dbo.Fact_Orders;
IF OBJECT_ID('dbo.Dim_Date', 'U') IS NOT NULL DROP TABLE dbo.Dim_Date;
IF OBJECT_ID('dbo.Dim_Time', 'U') IS NOT NULL DROP TABLE dbo.Dim_Time;
IF OBJECT_ID('dbo.Dim_Customer', 'U') IS NOT NULL DROP TABLE dbo.Dim_Customer;
IF OBJECT_ID('dbo.Dim_Seller', 'U') IS NOT NULL DROP TABLE dbo.Dim_Seller;
IF OBJECT_ID('dbo.Dim_Product', 'U') IS NOT NULL DROP TABLE dbo.Dim_Product;
GO

-- 2. إنشاء جدول Dim_Date
CREATE TABLE Dim_Date (
    date_key     INT          PRIMARY KEY,   -- مثال: 20170515
    full_date    DATE         NOT NULL,
    year         INT          NOT NULL,
    quarter      INT          NOT NULL,
    month        INT          NOT NULL,
    month_name   NVARCHAR(20) NOT NULL,
    day          INT          NOT NULL,
    day_of_week  INT          NOT NULL,
    day_name     NVARCHAR(20) NOT NULL,
    is_weekend   BIT          NOT NULL
);
GO

-- 3. إنشاء جدول Dim_Time (24 ساعة: 0 إلى 23)
CREATE TABLE Dim_Time (
    time_key     INT          PRIMARY KEY,   -- 0 إلى 23
    hour         INT          NOT NULL,      -- 0 إلى 23
    time_period  NVARCHAR(20) NOT NULL       -- Night / Morning / Afternoon / Evening
);
GO

-- تعبئة Dim_Time بـ 24 صف تلقائياً
;WITH HoursCTE AS (
    SELECT 0 AS h
    UNION ALL
    SELECT h + 1 FROM HoursCTE WHERE h < 23
)
INSERT INTO Dim_Time (time_key, hour, time_period)
SELECT
    h AS time_key,
    h AS hour,
    CASE
        WHEN h BETWEEN 0 AND 5   THEN N'Night'
        WHEN h BETWEEN 6 AND 11  THEN N'Morning'
        WHEN h BETWEEN 12 AND 17 THEN N'Afternoon'
        ELSE N'Evening'
    END AS time_period
FROM HoursCTE
OPTION (MAXRECURSION 24);
GO

-- 4. إنشاء جدول Dim_Customer
CREATE TABLE Dim_Customer (
    customer_key        INT IDENTITY(1,1) PRIMARY KEY,
    customer_id         NVARCHAR(50)    NOT NULL,
    customer_unique_id  NVARCHAR(50)    NOT NULL,
    customer_city       NVARCHAR(100)   NULL,
    customer_state      NVARCHAR(10)    NULL,
    customer_region     NVARCHAR(30)    NULL
);
GO

-- 5. إنشاء جدول Dim_Seller
CREATE TABLE Dim_Seller (
    seller_key    INT IDENTITY(1,1) PRIMARY KEY,
    seller_id     NVARCHAR(50)    NOT NULL,
    seller_city   NVARCHAR(100)   NULL,
    seller_state  NVARCHAR(10)    NULL
);
GO

-- 6. إنشاء جدول Dim_Product
CREATE TABLE Dim_Product (
    product_key         INT IDENTITY(1,1) PRIMARY KEY,
    product_id          NVARCHAR(50)    NOT NULL,
    product_category    NVARCHAR(100)   NULL,
    product_weight_g    FLOAT           NULL,
    product_length_cm   FLOAT           NULL,
    product_height_cm   FLOAT           NULL,
    product_width_cm    FLOAT           NULL
);
GO

-- 7. إنشاء جدول الحقائق Fact_Orders (Grain: order_item، بدون payment_value، مع time_key)
CREATE TABLE Fact_Orders (
    order_key               BIGINT IDENTITY(1,1) PRIMARY KEY,
    date_key                INT           NOT NULL,
    time_key                INT           NOT NULL,
    customer_key            INT           NOT NULL,
    seller_key              INT           NOT NULL,
    product_key             INT           NOT NULL,
    order_id                NVARCHAR(50)  NOT NULL,
    order_item_id           INT           NOT NULL,
    price                   DECIMAL(10,2) NOT NULL,
    freight_value           DECIMAL(10,2) NOT NULL,
    delivery_days           INT           NULL,
    delay_days              INT           NULL,
    estimated_delivery_days INT           NULL,
    seller_handover_days    INT           NULL,
    is_late                 BIT           NOT NULL,
    review_score            FLOAT         NULL,
    distance_km             FLOAT         NULL,
    order_status            NVARCHAR(30)  NOT NULL,

    CONSTRAINT FK_Fact_Date     FOREIGN KEY (date_key)     REFERENCES Dim_Date(date_key),
    CONSTRAINT FK_Fact_Time     FOREIGN KEY (time_key)     REFERENCES Dim_Time(time_key),
    CONSTRAINT FK_Fact_Customer FOREIGN KEY (customer_key) REFERENCES Dim_Customer(customer_key),
    CONSTRAINT FK_Fact_Seller   FOREIGN KEY (seller_key)   REFERENCES Dim_Seller(seller_key),
    CONSTRAINT FK_Fact_Product  FOREIGN KEY (product_key)  REFERENCES Dim_Product(product_key)
);
GO
USE olist_dw;
GO

-- 1. ملخص الجداول في SSMS (عدد الصفوف وعدد الأعمدة)
SELECT
    t.name AS Table_Name,
    SUM(p.rows) AS Total_Rows,
    COUNT(DISTINCT c.COLUMN_NAME) AS Total_Attributes
FROM sys.tables t
JOIN sys.partitions p
    ON t.object_id = p.object_id AND p.index_id IN (0, 1)
JOIN INFORMATION_SCHEMA.COLUMNS c
    ON t.name = c.TABLE_NAME AND c.TABLE_SCHEMA = 'dbo'
GROUP BY t.name
ORDER BY t.name;

-- 2. عرض كل Attribute في كل جدول مع عدد الصفوف المليانة والصفوف الفاضية بالأرقام
DECLARE @sql NVARCHAR(MAX) = N'';

SELECT @sql = STRING_AGG(
    CAST(
        N'SELECT ' +
        N'CAST(''' + c.TABLE_NAME + N''' AS NVARCHAR(128)) AS Table_Name, ' +
        N'CAST(''' + c.COLUMN_NAME + N''' AS NVARCHAR(128)) AS Attribute_Name, ' +
        N'CAST(COUNT([' + c.COLUMN_NAME + N']) AS BIGINT) AS Filled_Rows, ' +
        N'CAST(COUNT(*) - COUNT([' + c.COLUMN_NAME + N']) AS BIGINT) AS Null_Rows ' +
        N'FROM dbo.[' + c.TABLE_NAME + N']'
        AS NVARCHAR(MAX)
    ),
    N' UNION ALL '
) WITHIN GROUP (ORDER BY c.TABLE_NAME, c.ORDINAL_POSITION)
FROM INFORMATION_SCHEMA.COLUMNS c
WHERE c.TABLE_SCHEMA = 'dbo';

SET @sql = @sql + N' ORDER BY Table_Name, Attribute_Name;';

EXEC sp_executesql @sql;