USE master;
GO

DECLARE @BackupFile NVARCHAR(500);

SET @BackupFile =
    N"D:\KazNU\sql_backups\TicketService_20261209_035505.bak";

BEGIN TRY
    ALTER DATABASE TicketService
    SET SINGLE_USER
    WITH ROLLBACK IMMEDIATE;

    RESTORE DATABASE TicketService
    FROM DISK = @BackupFile
    WITH
        REPLACE,
        RECOVERY,
        CHECKSUM,
        STATS = 10;

    ALTER DATABASE TicketService
    SET MULTI_USER;

    PRINT N'База TicketService восстановлена.';
END TRY

BEGIN CATCH
    IF DB_ID(N'TicketService') IS NOT NULL
    BEGIN
        ALTER DATABASE TicketService
        SET MULTI_USER;
    END;

    PRINT N'Ошибка восстановления:';
    PRINT ERROR_MESSAGE();

    THROW;
END CATCH;
GO