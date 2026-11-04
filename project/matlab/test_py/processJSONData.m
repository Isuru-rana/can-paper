function [sender, command, data, nonce, valid] = processJSONData(jsonBytes, status)
    % Process JSON data received from Python
    %
    % Inputs:
    %   jsonBytes - uint8 array containing JSON string
    %   status - status code (0=no data, 1=valid data, -1=error)
    %
    % Outputs:
    %   sender - sender identity string
    %   command - command string
    %   data - data payload string
    %   nonce - message nonce (uint32)
    %   valid - boolean flag indicating if data is valid
    
    % Default values
    sender = '';
    command = '';
    data = '';
    nonce = uint32(0);
    valid = false;
    
    % Only process if status indicates valid data
    if status ~= 1
        return;
    end
    
    % Convert uint8 array to string, stopping at first zero
    jsonStr = '';
    for i = 1:length(jsonBytes)
        if jsonBytes(i) == 0
            break;  % Stop at first null character
        end
        jsonStr = [jsonStr, char(jsonBytes(i))];
    end
    
    % Only process if we have valid JSON
    if ~isempty(jsonStr) && jsonStr(1) == '{'
        try
            % Parse JSON
            jsonData = jsondecode(jsonStr);
            
            % Extract fields if they exist
            if isfield(jsonData, 'n')
                sender = jsonData.n;
            end
            
            if isfield(jsonData, 'c')
                command = jsonData.c;
            end
            
            if isfield(jsonData, 'd')
                data = jsonData.d;
            end
            
            if isfield(jsonData, 't')
                nonce = uint32(jsonData.t);
            end
            
            % Set valid flag to true
            valid = true;
        catch e
            warning('JSON parsing error: %s', e.message);
        end
    end
end