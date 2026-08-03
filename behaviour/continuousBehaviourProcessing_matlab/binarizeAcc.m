function accBinary = binarizeAcc(acceleration, fillWindow, addFrame, fltVal)
% Binarising acceleration time points on basis of zero vs some value
    % fillWindow will fill any gaps in the acceleration time series that
    % occur for less than 1TR with the previous marker

    % addFrame is used to add a 1TR preceding window to all acceleration
    % events. This was to account for any decision making that would go
    % into the acceleration events

    % Initialise the accBinary variable to store binarised acceleration data
    accBinary = zeros(length(acceleration),width(acceleration));
    % Loop across participants
    for j = 1:width(acceleration)
        % fltVal scales participant-wise SD threshold:
        sdThresh = fltVal * std(acceleration(:, j));

        % Loop across timepoints
        for i = 1:length(acceleration)
            % Convert all non-zero events into acceleration windows (1)
            if abs(acceleration(i,j)) > sdThresh
                accBinary(i,j) = 1;
            else
            % Convert all zero events into non-acceleration windows (0)
                accBinary(i,j) = 0;
            end
        end
    end
    
    if fillWindow == true
        % Single occurence windows are converted into preceding event
        for j = 1:width(acceleration)
            for i = 2:length(acceleration)-1
                if accBinary(i-1,j)==accBinary(i+1,j)
                    if accBinary(i-1,j)~=accBinary(i,j)
                        if accBinary(i,j) == 0
                            accBinary(i,j) = 1;
                        else
                            accBinary(i,j) = 0;
                        end
                    end
                end
            end
        end
    end
    
    if addFrame == true
        % Considering that the decision for acceleration precedes actual
        % acceleration, a preceding window is ideal to look into underlying
        % computation.
        
        % Adding a 1 TR window before every acceleration time point
        for j = 1:width(acceleration)
            for i = 2:length(acceleration)
                if accBinary(i-1,j)~=accBinary(i,j)
                   if accBinary(i,j)==1
                       accBinary(i-1,j)=1;
                   end
                end
            end
        end
    end

end