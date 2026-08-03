function calcKinematics(myFolder,pattern, val_ind, arl_in,time_ind, strength_ind, disp_ind, vel_ind, acc_ind, jerk_ind)
% The function takes in cleaned and pre-processed behaviour time series and
% calculates the kinematics for that participant

% myFolder specifies the path to be checked for sources files, pattern
% tells the function the name pattern of the files to be looked for
% val_ind, arl_in, time_ind specify the indices for valence, arousal and
% the time in the source files. Displacement, velocity and acceleration
% indices specify the indices where the corresponding kinematics values are
% to filled in. 

    % Get a list of all files in the folder with the desired file name pattern.
    filePattern = fullfile(myFolder, pattern); % Change to whatever pattern you need.
    theFiles = dir(filePattern);
    
    % Loop through the file list
    for k = 1 : length(theFiles)
        baseFileName = theFiles(k).name;
        fullFileName = fullfile(theFiles(k).folder, baseFileName);
        fprintf(1, 'Now reading %s\n', fullFileName);
    
        % Read in the participant data
        emo_data = readmatrix(fullFileName);
        
        % Initialize empty rows and fill them with zeros, to be filled later
        emo_data(1,disp_ind) = zeros();% Displacement
        emo_data(1,vel_ind) = zeros();% Velocity
        emo_data(1,acc_ind) = zeros();% Acceleration
        
        fprintf(1, 'Calculating resultant displacement, velocity and accelaration \n')
        
        % Indexes from 2 because Intensity at t = 0/1 will be 0
        for i = 1:length(emo_data)
            % Calculate the intensity of emotion at each
            % consecutive time frame.
            % Intensity  = sqrt (valence(t)^2 + arousal(t)^2)
            emo_data(i,strength_ind) = sqrt( (emo_data(i,val_ind) + emo_data(i,arl_in) )^2 );
        end
        
        % Indexes from 2 because Displacement at t = 0/1 will be 0
        for i = 2:length(emo_data)-1
            % Calculate the displacement of the joystick at each
            % consecutive time frame.
            % Displacement = sqrt( (valence(t) - valence(t-1))^2 + (arousal(t) - arousal(t-1))^2)
            emo_data(i, disp_ind) = sqrt( (emo_data(i+1, val_ind) - emo_data(i-1, val_ind) )^2 +  (emo_data(i+1, arl_in) - emo_data(i-1, arl_in) )^2 );
        end


        % Indexes from 2 because velocity at t = 0/1 will be 0
        for i = 3:length(emo_data)-1
            % Calculate the velocity of the joystick at each
            % consecutive time frame.
            % Velocity = displacement(t-1:t)/time(t-(t-1))
            emo_data(i, vel_ind) = emo_data(i, disp_ind) / (2*((emo_data(i, time_ind) - emo_data(i-1, time_ind))));
        end
    
        % Indexes from 4 because Acceleration at initial two time points will be 0
        for i = 4:length(emo_data)-1
            % Calculate the acceleration 
            % Acceleration = (velocity(t) - velocity(t-1))/time(t-(t-1))
            emo_data(i,acc_ind) = (emo_data(i+1, vel_ind) - emo_data(i-1, vel_ind)) / (2*(emo_data(i, time_ind) - emo_data(i-1, time_ind)));
        end
    

        for i = 5:length(emo_data)-1
            % Calculate the acceleration 
            % Acceleration = (velocity(t) - velocity(t-1))/time(t-(t-1))
            emo_data(i,jerk_ind) = (emo_data(i+1, acc_ind)-emo_data(i-1, acc_ind)) / (2*(emo_data(i,time_ind)-emo_data(i-1,time_ind)));
        end
        % Write the values to the specified file
        writematrix(emo_data, fullFileName,'WriteMode','overwrite');

    end

end
