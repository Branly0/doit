## this is the todo list backend remake 

    In this space i will have only the backend running as a primary tool and a test web front end to see all the feature working good

    this will incloude features like:
        - task adding
        - task notifyings
        - task deletion
        - edit task
    
    the task will have properties like 
        - name
        - priority
        - type(recurring, one_time, continuous)  ## For recurring task a frequency and prefred time could be used. For one_time the start_time and end_time could be used, Continuous is empty this will be. all this will also be attribuets but the code will be such when one type is choosen then the only the apropriate attribute is requied in the api request and the rest can be nullable
        - notes
        - is_done
    
    the users will have properties like
        - name
        - email ## no need for a password field since i will do it a google authentication based prooject 