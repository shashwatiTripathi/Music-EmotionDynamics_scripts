function [valence, arousal, strength, displacement, time, velocity, acceleration, jerk] = disFeat_Exact(myFolder,pattern,val_ind, arl_ind, strength_ind, disp_ind, time_ind, vel_ind,acc_ind, jerk_ind)  

% This function has been create to extract state and kinematics information
% from participant files with ease without having to call out each
% individual participant repeatedly. 

    % Get a list of all files in the folder with the desired file name pattern.
    filePattern = fullfile(myFolder, pattern); % Change to whatever pattern you need.
    % Contains the names/locations of files with specified name pattern
    theFiles = dir(filePattern);
    
    % Initialise empty vectors of required length
    valence = [1,length(theFiles)];
    arousal = [1,length(theFiles)];
    strength = [1,length(theFiles)];
    displacement = [1,length(theFiles)];
    velocity = [1,length(theFiles)];
    time = [1,length(theFiles)];
    acceleration = [1,length(theFiles)];
    jerk = [1,length(theFiles)];

    % Loop across files/participant numbers
    for k = 1 : length(theFiles)
        baseFileName = theFiles(k).name;
        fullFileName = fullfile(theFiles(k).folder, baseFileName);
        fprintf(1, 'Now reading %s\n', fullFileName);
        
        % Load participant data files
        emo_fdata = readmatrix(fullFileName);
        
        % Look across each time points
        for i = 1: length(emo_fdata)
            % Indexing out each variable and filling empty arrays
            valence(i,k) = emo_fdata(i,val_ind);
            arousal(i,k) = emo_fdata(i,arl_ind);
            strength(i,k) = emo_fdata(i,strength_ind);
            displacement(i,k) = emo_fdata(i,disp_ind);
            time(i,k) = emo_fdata(i,time_ind);
            velocity(i,k) = emo_fdata(i,vel_ind);
            acceleration(i,k) = emo_fdata(i,acc_ind);
            jerk(i,k) = emo_fdata(i,jerk_ind);
        end
            
    end
    
end


