function logMessageData(sender, command, data, nonce, valid)
    % Log message data to a file for later analysis
    %
    % Inputs:
    %   sender - sender identity string
    %   command - command string
    %   data - data payload string
    %   nonce - message nonce (uint32)
    %   valid - boolean flag indicating if data is valid
    
    % Only log if data is valid
    if ~valid
        return;
    end
    
    % Create log filename with date
    persistent logFile;
    if isempty(logFile)
        dateStr = datestr(now, 'yyyymmdd');
        logFile = ['message_log_', dateStr, '.csv'];
        
        % Create header if file doesn't exist
        if ~exist(logFile, 'file')
            fid = fopen(logFile, 'w');
            fprintf(fid, 'Timestamp,Sender,Command,Nonce,Data\n');
            fclose(fid);
        end
    end
    
    % Get current timestamp
    timestamp = datestr(now, 'yyyy-mm-dd HH:MM:SS.FFF');
    
    % Sanitize data for CSV (replace commas with semicolons)
    sanitizedData = strrep(data, ',', ';');
    
    % Append log entry
    try
        fid = fopen(logFile, 'a');
        fprintf(fid, '%s,%s,%s,%d,"%s"\n', timestamp, sender, command, nonce, sanitizedData);
        fclose(fid);
    catch e
        warning('Error writing to log file: %s', e.message);
    end
end