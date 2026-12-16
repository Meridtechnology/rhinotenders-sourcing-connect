-- Oracle EBS / APEX outbound polling example (closed-firewall mode)
-- Prerequisite: Oracle Network ACL allowing outbound HTTPS to api.rhinotenders.com
-- Load your Connect API key from a secure vault (Oracle Wallet / Vault).

SET DEFINE OFF;

DECLARE
    l_clob          CLOB;
    l_after_id      NUMBER := 0; -- Read from your internal cursor table
    l_api_key       VARCHAR2(200) := ''; -- Load from Oracle Wallet / secure secret store
    l_url           VARCHAR2(500);
BEGIN
    l_url := 'https://api.rhinotenders.com/api/v1/connect/events?after_id=' || l_after_id || CHR(38) || 'limit=50';

    apex_web_service.g_request_headers(1).name  := 'Authorization';
    apex_web_service.g_request_headers(1).value := 'Bearer ' || l_api_key;
    apex_web_service.g_request_headers(2).name  := 'Accept';
    apex_web_service.g_request_headers(2).value := 'application/json';

    l_clob := apex_web_service.make_rest_request(
        p_url              => l_url,
        p_http_method      => 'GET',
        p_transfer_timeout => 20
    );

    -- Parse l_clob via JSON_TABLE (Oracle 12c+): extract data.events[] and persist data.next_after_id
    DBMS_OUTPUT.PUT_LINE('HTTP Status: ' || apex_web_service.g_status_code);
END;
/
