function behavProcess(myFolder, pattern, destFin, timeprd, incmt, rescaleData, deadzone, normalizeData, dzFac, val_ind, arl_ind, RangeMax, RangeMin, InputMax, InputMin)
    % The following code takes in raw participant behavioural data from
    % specified location (myFolder), downsamples it to specified timeperiod
    % (timeprd), with specified increments(incmts). Then it rescales the
    % downsampled participant data to a specified range (RangeMax,
    % RangeMin) from the inherent input range (InputMax, InputMin). If the
    % deadzone variable is true it then applies a deadzone at the center of
    % a specified threshold (dzFac). Finally it writes the processed data
    % to a file named sub-%%_processed.csv

    % Read in the file location details
    filePattern = fullfile(myFolder, pattern); % Change to whatever pattern you need.
    theFiles = dir(filePattern);

    % Initialization of variables
    timescale = (0:incmt:timeprd)';
    val_data = zeros(length(timescale),length(theFiles));
    arl_data = zeros(length(timescale),length(theFiles));
    normVal = zeros(length(timescale),length(theFiles));
    normArl = zeros(length(timescale),length(theFiles));
    valData = zeros(length(timescale),length(theFiles));
    arlData = zeros(length(timescale),length(theFiles));
    
    % DOWNSAMPLING
    % Loop over file list and read in the behaviour data
    for k = 1 : length(theFiles)
        baseFileName = theFiles(k).name;
        fullFileName = fullfile(theFiles(k).folder, baseFileName);
        fprintf(1, 'Now reading %s\n', baseFileName);

        % Read in the file
        emo_data = readmatrix(fullFileName);

        %Loop over the num of observations in the final table
        
        for i = 1:length(timescale)
            % Timescale is a incmt multiple of every observation num
            cond = round((i-1)*incmt,2);
            % Check which timepoints come close to the established timepoint (cond)
            [minVal,minInd] = min(abs(emo_data(:,2)-cond));
            % Index out closest timepoint from the original data
            val_data(i,k) = emo_data(minInd,val_ind);
            arl_data(i,k) = emo_data(minInd,arl_ind);
        end
    end
    
    % RESCALING
    % Rescale the valence and arousal datapoints to specified range
    if rescaleData == true
        for k = 1 : length(theFiles)
            % Rescales the data to specified range
            valData(:,k) = rescale(val_data(:,k),RangeMin,RangeMax,"InputMax",InputMax,"InputMin",InputMin);
            arlData(:,k) = rescale(arl_data(:,k),RangeMin,RangeMax,'InputMax',InputMax,'InputMin',InputMin);
        end
    else
        valData = val_data;
        arlData = arl_data;
    end
    
    % DEADZONING
    % Apply deadzone and center participant data across participants
    % within time points
    if deadzone == true
        for k = 1 : length(theFiles)
            for rowInd = 1:length(timescale)
                % Anything between +/- deadzone filter is made zero for
                % both valence and arousal
                if valData(rowInd,k) <= dzFac && valData(rowInd,k) >= -dzFac
                   valData(rowInd,k) = 0;
                end
                if arlData(rowInd,k) <= dzFac && arlData(rowInd,k) >= -dzFac
                   arlData(rowInd,k) = 0;
                end
            end
        end
    end
    
    % NORMALIZATION
    if normalizeData == true
        % Normalize participant responses
        valData = normalize(valData, 1,"zscore");
        arlData = normalize(arlData, 1,"zscore");
    end
    
    % SAVING FINAL DATA
    % Output the final data and save it to specified file format
    for k = 1 : length(theFiles)
        baseFileName = theFiles(k).name;
        name = split(baseFileName,"_");
        fprintf(1, 'Now preparing to write processed data for subject %s\n', name{1});        
        final_table = zeros(length(timescale),3);
        final_table(:,1) = timescale; % Timescale created by us
        final_table(:,2) = valData(:,k); % Initial 5 time points are zero
        final_table(:,3) = arlData(:,k); % Initial 5 time points are zero
        %final_table(1,:) = zeros(1,width(final_table));
        resultname = strcat(destFin, name{1},'_processed.csv');
        writematrix(final_table,resultname,"WriteMode","overwrite");
    end
end

    
    

