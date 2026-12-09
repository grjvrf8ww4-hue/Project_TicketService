USE master;
GO

IF NOT EXISTS (
    SELECT 1
    FROM sys.server_principals
    WHERE name = N'NightPassAppLogin'
)
BEGIN
    CREATE LOGIN NightPassAppLogin
    WITH PASSWORD = N'CHANGE_THIS_STRONG_PASSWORD',
         CHECK_POLICY = ON,
         CHECK_EXPIRATION = OFF;
END;
GO

USE TicketService;
GO

IF NOT EXISTS (
    SELECT 1
    FROM sys.database_principals
    WHERE name = N'NightPassAppUser'
)
BEGIN
    CREATE USER NightPassAppUser
    FOR LOGIN NightPassAppLogin;
END;
GO

IF NOT EXISTS (
    SELECT 1
    FROM sys.database_principals
    WHERE name = N'NightPassAppRole'
)
BEGIN
    CREATE ROLE NightPassAppRole;
END;
GO

ALTER ROLE NightPassAppRole
ADD MEMBER NightPassAppUser;
GO

GRANT SELECT ON dbo.categories
TO NightPassAppRole;

GRANT SELECT ON dbo.organizers
TO NightPassAppRole;

GRANT SELECT ON dbo.venues
TO NightPassAppRole;

GRANT SELECT, INSERT, UPDATE
ON dbo.events
TO NightPassAppRole;

GRANT SELECT ON dbo.seats
TO NightPassAppRole;

GRANT SELECT, UPDATE
ON dbo.event_seats
TO NightPassAppRole;

GRANT SELECT, INSERT, UPDATE
ON dbo.users
TO NightPassAppRole;

GRANT SELECT
ON dbo.orders
TO NightPassAppRole;

GRANT SELECT
ON dbo.tickets
TO NightPassAppRole;

GRANT SELECT
ON dbo.payments
TO NightPassAppRole;

GRANT SELECT, INSERT, UPDATE, DELETE
ON dbo.reviews
TO NightPassAppRole;

GRANT SELECT
ON dbo.v_event_afisha
TO NightPassAppRole;

GRANT SELECT
ON dbo.v_event_revenue
TO NightPassAppRole;

GRANT SELECT
ON dbo.v_venue_load
TO NightPassAppRole;

GRANT EXECUTE
ON dbo.usp_BuyTicket
TO NightPassAppRole;

GRANT EXECUTE
ON dbo.usp_CancelOrder
TO NightPassAppRole;

GRANT EXECUTE
ON dbo.usp_FindTicketsByEvent
TO NightPassAppRole;

GRANT EXECUTE
ON dbo.usp_SearchEvents
TO NightPassAppRole;
GO

IF EXISTS (
    SELECT 1
    FROM sys.check_constraints
    WHERE name = N'CK_payments_status'
)
BEGIN
    ALTER TABLE dbo.payments
    DROP CONSTRAINT CK_payments_status;
END;
GO

ALTER TABLE dbo.payments
ADD CONSTRAINT CK_payments_status
CHECK (
    status IN (
        N'pending',
        N'success',
        N'failed',
        N'refunded'
    )
);
GO

PRINT N'Учётная запись приложения настроена.';
PRINT N'Статус refunded добавлен.';
GO