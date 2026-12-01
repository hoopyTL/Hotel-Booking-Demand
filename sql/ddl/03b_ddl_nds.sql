-- ============================================================================
-- 03b_ddl_nds.sql
-- Thiết kế tầng Normalized Data Store (NDS - Chuẩn 3NF) trong schema [nds]
-- Kiến trúc 3 tầng chuẩn Vincent Rainardi: Source -> Staging -> NDS (3NF) -> DDS
-- ============================================================================

USE [HotelBooking_DW];
GO

IF NOT EXISTS (SELECT * FROM sys.schemas WHERE name = N'nds')
    EXEC('CREATE SCHEMA [nds]');
GO

-- 1. nds.Hotel (Thực thể Khách sạn chuẩn 3NF)
IF OBJECT_ID(N'nds.Hotel', N'U') IS NULL
BEGIN
    CREATE TABLE [nds].[Hotel] (
        [hotel_nds_id]  INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        [hotel_code]    VARCHAR(10)       NOT NULL,
        [hotel_name]    VARCHAR(100)      NOT NULL UNIQUE,
        [city]          VARCHAR(50)       NOT NULL,
        [country]       VARCHAR(50)       NOT NULL,
        [source_system] VARCHAR(50)       NOT NULL DEFAULT 'PMS_CSV',
        [created_date]  DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME(),
        [updated_date]  DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME()
    );
END
GO

-- 2. nds.Country (Thực thể Quốc gia chuẩn 3NF)
IF OBJECT_ID(N'nds.Country', N'U') IS NULL
BEGIN
    CREATE TABLE [nds].[Country] (
        [country_nds_id] INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        [country_iso3]   VARCHAR(10)       NOT NULL UNIQUE,
        [country_name]   NVARCHAR(100)     NULL,
        [region]         NVARCHAR(50)      NULL,
        [source_system]  VARCHAR(50)       NOT NULL DEFAULT 'PMS_CSV',
        [created_date]   DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME(),
        [updated_date]   DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME()
    );
END
GO

-- 3. nds.Market_Segment (Thực thể Phân khúc thị trường chuẩn 3NF)
IF OBJECT_ID(N'nds.Market_Segment', N'U') IS NULL
BEGIN
    CREATE TABLE [nds].[Market_Segment] (
        [market_segment_nds_id] INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        [market_segment_name]   VARCHAR(100)      NOT NULL UNIQUE,
        [segment_group]         VARCHAR(50)       NOT NULL,
        [source_system]         VARCHAR(50)       NOT NULL DEFAULT 'PMS_CSV',
        [created_date]          DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME(),
        [updated_date]          DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME()
    );
END
GO

-- 4. nds.Distribution_Channel (Thực thể Kênh phân phối chuẩn 3NF)
IF OBJECT_ID(N'nds.Distribution_Channel', N'U') IS NULL
BEGIN
    CREATE TABLE [nds].[Distribution_Channel] (
        [distribution_channel_nds_id] INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        [distribution_channel_name]   VARCHAR(100)      NOT NULL UNIQUE,
        [source_system]               VARCHAR(50)       NOT NULL DEFAULT 'PMS_CSV',
        [created_date]                DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME(),
        [updated_date]                DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME()
    );
END
GO

-- 5. nds.Room_Type (Thực thể Hạng phòng chuẩn 3NF)
IF OBJECT_ID(N'nds.Room_Type', N'U') IS NULL
BEGIN
    CREATE TABLE [nds].[Room_Type] (
        [room_type_nds_id] INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        [room_type_code]   VARCHAR(10)       NOT NULL UNIQUE,
        [source_system]    VARCHAR(50)       NOT NULL DEFAULT 'PMS_CSV',
        [created_date]     DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME(),
        [updated_date]     DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME()
    );
END
GO

-- 6. nds.Meal_Plan (Tách chuẩn 3NF - trước khi phi chuẩn hóa vào Junk Dim_Booking_Profile ở DDS)
IF OBJECT_ID(N'nds.Meal_Plan', N'U') IS NULL
BEGIN
    CREATE TABLE [nds].[Meal_Plan] (
        [meal_nds_id]      INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        [meal_code]        VARCHAR(20)       NOT NULL UNIQUE,
        [meal_description] VARCHAR(100)      NOT NULL,
        [source_system]    VARCHAR(50)       NOT NULL DEFAULT 'PMS_CSV',
        [created_date]     DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME(),
        [updated_date]     DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME()
    );
END
GO

-- 7. nds.Deposit_Policy (Tách chuẩn 3NF)
IF OBJECT_ID(N'nds.Deposit_Policy', N'U') IS NULL
BEGIN
    CREATE TABLE [nds].[Deposit_Policy] (
        [deposit_nds_id] INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        [deposit_type]   VARCHAR(50)       NOT NULL UNIQUE,
        [source_system]  VARCHAR(50)       NOT NULL DEFAULT 'PMS_CSV',
        [created_date]   DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME(),
        [updated_date]   DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME()
    );
END
GO

-- 8. nds.Customer_Category (Tách chuẩn 3NF)
IF OBJECT_ID(N'nds.Customer_Category', N'U') IS NULL
BEGIN
    CREATE TABLE [nds].[Customer_Category] (
        [customer_cat_nds_id] INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        [customer_type]       VARCHAR(50)       NOT NULL UNIQUE,
        [source_system]       VARCHAR(50)       NOT NULL DEFAULT 'PMS_CSV',
        [created_date]        DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME(),
        [updated_date]        DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME()
    );
END
GO

-- 9. nds.Reservation_Status (Thực thể Trạng thái đặt phòng chuẩn 3NF)
IF OBJECT_ID(N'nds.Reservation_Status', N'U') IS NULL
BEGIN
    CREATE TABLE [nds].[Reservation_Status] (
        [status_nds_id]      INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        [reservation_status] VARCHAR(50)       NOT NULL UNIQUE,
        [is_canceled]        BIT               NOT NULL,
        [source_system]      VARCHAR(50)       NOT NULL DEFAULT 'PMS_CSV',
        [created_date]       DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME(),
        [updated_date]       DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME()
    );
END
GO

-- 10. nds.Partner (Thực thể Đại lý / Công ty chuẩn 3NF)
IF OBJECT_ID(N'nds.Partner', N'U') IS NULL
BEGIN
    CREATE TABLE [nds].[Partner] (
        [partner_nds_id]   INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        [agent_id]         VARCHAR(20)       NOT NULL,
        [company_id]       VARCHAR(20)       NOT NULL,
        [has_agent_flag]   BIT               NOT NULL,
        [has_company_flag] BIT               NOT NULL,
        [source_system]    VARCHAR(50)       NOT NULL DEFAULT 'PMS_CSV',
        [created_date]     DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME(),
        [updated_date]     DATETIME2(0)      NOT NULL DEFAULT SYSDATETIME(),
        CONSTRAINT [UQ_nds_Partner] UNIQUE ([agent_id], [company_id])
    );
END
GO

-- 11. nds.Booking (Bảng Giao dịch đặt phòng chuẩn 3NF trung tâm của tầng NDS)
IF OBJECT_ID(N'nds.Booking', N'U') IS NULL
BEGIN
    CREATE TABLE [nds].[Booking] (
        [booking_nds_id]                 BIGINT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        [booking_source_id]              BIGINT               NOT NULL UNIQUE,
        [batch_id]                       INT                  NOT NULL,
        -- 11 Khóa ngoại 3NF liên kết 10 thực thể chuẩn hóa
        [hotel_nds_id]                   INT                  NOT NULL,
        [country_nds_id]                 INT                  NOT NULL,
        [market_segment_nds_id]          INT                  NOT NULL,
        [distribution_channel_nds_id]    INT                  NOT NULL,
        [reserved_room_nds_id]           INT                  NOT NULL,
        [assigned_room_nds_id]           INT                  NOT NULL,
        [meal_nds_id]                    INT                  NOT NULL,
        [deposit_nds_id]                 INT                  NOT NULL,
        [customer_cat_nds_id]            INT                  NOT NULL,
        [status_nds_id]                  INT                  NOT NULL,
        [partner_nds_id]                 INT                  NOT NULL,
        -- Các mốc ngày nghiệp vụ (chuẩn DATE)
        [arrival_date]                   DATE                 NOT NULL,
        [booking_date]                   DATE                 NOT NULL,
        [reservation_status_date]        DATE                 NOT NULL,
        -- Thuộc tính giao dịch & chỉ số đã chuẩn hóa
        [lead_time]                      INT                  NOT NULL,
        [stays_in_weekend_nights]        INT                  NOT NULL,
        [stays_in_week_nights]           INT                  NOT NULL,
        [total_nights]                   INT                  NOT NULL,
        [adults]                         INT                  NOT NULL,
        [children]                       INT                  NOT NULL,
        [babies]                         INT                  NOT NULL,
        [total_guests]                   INT                  NOT NULL,
        [adr]                            DECIMAL(12,2)        NOT NULL,
        [estimated_revenue]              DECIMAL(14,2)        NOT NULL,
        [actual_revenue]                 DECIMAL(14,2)        NOT NULL,
        [lost_revenue]                   DECIMAL(14,2)        NOT NULL,
        [is_repeated_guest]              BIT                  NOT NULL,
        [booking_changes]                INT                  NOT NULL,
        [days_in_waiting_list]           INT                  NOT NULL,
        [required_car_parking_spaces]    INT                  NOT NULL,
        [total_of_special_requests]      INT                  NOT NULL,
        [previous_cancellations]         INT                  NOT NULL,
        [previous_bookings_not_canceled] INT                  NOT NULL,
        -- Cờ chất lượng dữ liệu
        [is_room_changed]                BIT                  NOT NULL DEFAULT 0,
        [is_adr_outlier]                 BIT                  NOT NULL DEFAULT 0,
        [is_zero_guest]                  BIT                  NOT NULL DEFAULT 0,
        [is_exact_duplicate]             BIT                  NOT NULL DEFAULT 0,
        -- Audit NDS chuẩn Vincent Rainardi
        [source_system]                  VARCHAR(50)          NOT NULL DEFAULT 'PMS_CSV',
        [created_date]                   DATETIME2(0)         NOT NULL DEFAULT SYSDATETIME(),
        [updated_date]                   DATETIME2(0)         NOT NULL DEFAULT SYSDATETIME(),
        -- Ràng buộc khóa ngoại 3NF
        CONSTRAINT [FK_nds_Booking_Hotel]        FOREIGN KEY ([hotel_nds_id])                REFERENCES [nds].[Hotel]([hotel_nds_id]),
        CONSTRAINT [FK_nds_Booking_Country]      FOREIGN KEY ([country_nds_id])              REFERENCES [nds].[Country]([country_nds_id]),
        CONSTRAINT [FK_nds_Booking_MarketSeg]    FOREIGN KEY ([market_segment_nds_id])       REFERENCES [nds].[Market_Segment]([market_segment_nds_id]),
        CONSTRAINT [FK_nds_Booking_DistChannel]  FOREIGN KEY ([distribution_channel_nds_id]) REFERENCES [nds].[Distribution_Channel]([distribution_channel_nds_id]),
        CONSTRAINT [FK_nds_Booking_ResRoom]      FOREIGN KEY ([reserved_room_nds_id])        REFERENCES [nds].[Room_Type]([room_type_nds_id]),
        CONSTRAINT [FK_nds_Booking_AssRoom]      FOREIGN KEY ([assigned_room_nds_id])        REFERENCES [nds].[Room_Type]([room_type_nds_id]),
        CONSTRAINT [FK_nds_Booking_Meal]         FOREIGN KEY ([meal_nds_id])                 REFERENCES [nds].[Meal_Plan]([meal_nds_id]),
        CONSTRAINT [FK_nds_Booking_Deposit]      FOREIGN KEY ([deposit_nds_id])              REFERENCES [nds].[Deposit_Policy]([deposit_nds_id]),
        CONSTRAINT [FK_nds_Booking_CustCat]      FOREIGN KEY ([customer_cat_nds_id])         REFERENCES [nds].[Customer_Category]([customer_cat_nds_id]),
        CONSTRAINT [FK_nds_Booking_Status]       FOREIGN KEY ([status_nds_id])               REFERENCES [nds].[Reservation_Status]([status_nds_id]),
        CONSTRAINT [FK_nds_Booking_Partner]      FOREIGN KEY ([partner_nds_id])              REFERENCES [nds].[Partner]([partner_nds_id])
    );
END
GO

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = N'IX_nds_Booking_BatchId' AND object_id = OBJECT_ID(N'nds.Booking'))
    CREATE INDEX [IX_nds_Booking_BatchId] ON [nds].[Booking] ([batch_id]);
GO
