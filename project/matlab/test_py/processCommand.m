function [value, unit, timestamp] = processCommand(command, data, valid)
    % Process command and data received from serial message
    %
    % Inputs:
    %   command - command string
    %   data - data payload string
    %   valid - boolean flag indicating if data is valid
    %
    % Outputs:
    %   value - numeric value extracted from data
    %   unit - unit string for the value
    %   timestamp - timestamp string
    
    % Default values
    value = 0;
    unit = '';
    timestamp = datestr(now, 'yyyy-mm-dd HH:MM:SS');
    
    % Only process if data is valid
    if ~valid
        return;
    end
    
    % Process based on command type
    switch command
        case 's' % Status command
            % Try to extract a numeric value if present
            try
                % Look for patterns like "speed: 45 mph" or "temp: 78.5 C"
                pattern = '(\d+\.?\d*)\s*([a-zA-Z%]*)';
                [matches, tokens] = regexp(data, pattern, 'match', 'tokens');
                
                if ~isempty(tokens)
                    % Extract first numeric value and unit
                    value = str2double(tokens{1}{1});
                    if length(tokens{1}) > 1
                        unit = tokens{1}{2};
                    end
                end
            catch
                % If parsing fails, keep defaults
            end
            
        case 'd' % Data command
            % Try to parse as a direct numeric value
            try
                value = str2double(data);
            catch
                % If parsing fails, keep defaults
            end
            
        case 'a' % Alert command
            % For alerts, set value to 1 (meaning alert active)
            value = 1;
            unit = 'alert';
            
        otherwise
            % For unknown commands, try to extract numeric values
            try
                value = str2double(regexprep(data, '[^0-9.]', ''));
            catch
                % If parsing fails, keep defaults
            end
    end
end