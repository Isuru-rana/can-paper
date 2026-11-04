function pythonSerialReader(block)
% Level-2 MATLAB S-Function for reading serial data from Python
% Enhanced version with better error handling and status feedback

setup(block);

%% Function: setup =====================================================
function setup(block)
    % Register parameters
    block.NumDialogPrms = 0;

    % Register number of input and output ports
    block.NumInputPorts = 0;
    block.NumOutputPorts = 2;  % First output is JSON data, second is status

    % Setup port properties for JSON data output
    block.OutputPort(1).DatatypeID = 3; % uint8
    block.OutputPort(1).Dimensions = [1, 512];  % Increased buffer size
    block.OutputPort(1).Complexity = 'Real';
    block.OutputPort(1).SamplingMode = 'Sample';
    
    % Setup port properties for status output
    block.OutputPort(2).DatatypeID = 1; % double
    block.OutputPort(2).Dimensions = 1;
    block.OutputPort(2).Complexity = 'Real';
    block.OutputPort(2).SamplingMode = 'Sample';

    % Set block sample time
    block.SampleTimes = [0.05 0];  % [period, offset] - increased sampling rate

    % Set the block simStateCompliance
    block.SimStateCompliance = 'DefaultSimState';

    % Register methods
    block.RegBlockMethod('Start', @Start);
    block.RegBlockMethod('Outputs', @Outputs);
    block.RegBlockMethod('Terminate', @Terminate);

%% Function: Start =====================================================
function Start(block)
    % Initialize Python interface
    disp('Starting Python Serial Reader...');
    try
        % Add current directory to Python path
        currentDir = pwd;
        if count(py.sys.path, currentDir) == 0
            insert(py.sys.path, int32(0), currentDir);
            disp(['Added current directory to Python path: ' currentDir]);
        end
        
        % Verify module can be imported
        mod = py.importlib.import_module('matlab_receiver');
        disp('Successfully imported matlab_receiver module');
    catch e
        warning('Failed to initialize Python interface: %s', char(e.message));
    end
    disp('Python Serial Reader initialization complete');

%% Function: Outputs ==================================================
function Outputs(block)
    % Call Python function and set output
    jsonBytes = zeros(1, 512, 'uint8'); % Default empty message with larger buffer
    status = 0; % 0 = no data, 1 = valid data, -1 = error
    
    try
        % Call Python function
        result = py.matlab_receiver.get_message('BCM', 'COM3', int32(115200), false);
        
        if ~isempty(result)
            % Convert to MATLAB char array
            str = char(result);
            
            % Check if it contains an error
            if contains(str, '"error"')
                status = -1;
                disp(['Error from Python: ' str]);
            else
                % Check if it contains actual data or just "no_data" status
                if ~contains(str, '"status":"no_data"')
                    status = 1;
                end
            end
            
            % Convert to uint8 array
            data = uint8(str);
            
            % Copy data safely
            len = min(length(data), 512);
            if len > 0
                jsonBytes(1:len) = data(1:len);
            end
        end
    catch e
        warning('Error calling Python: %s', char(e.message));
        status = -1;
    end
    
    % Set outputs
    block.OutputPort(1).Data = jsonBytes;
    block.OutputPort(2).Data = status;

%% Function: Terminate ================================================
function Terminate(block)
    % Clean up Python resources
    disp('Terminating Python Serial Reader...');
    try
        % This will run Python code to clean up resources
        py.matlab_receiver.cleanup();
    catch
        % If cleanup function doesn't exist, that's fine
    end
    disp('Python Serial Reader terminated');