"""
Project 2

The wire starts at T1 and the liquid is at T0.
The left end stays at T0. The right end and the sides are insulated.

lambda_ = (k / (rho * cp)) * (ht / hx**2)
lambda_ has to be less than 0.5 for this method to work.

For the cooling question, run the program again with longer final times.
The insulated end is the last part to cool. Exact T0 is approached over time,
so state how close to T0 you consider cooled, such as within 1 K.
"""

import matplotlib.pyplot as plt #Lets us make the graph.
import numpy as np #Lets us make arrays for the temperatures.
from typing import Tuple #Lets us show the types of the values returned together.


# Ask for one positive number and check the answer.

def inputPositiveValueWithUnits(datumName: str, datumUnit: str) -> float:

    while True: #Asks again if the number is zero or negative.

        answer = float(input("Please enter {} in {}: ".format(datumName, datumUnit))) #Gets the number from the user.

        if answer > 0:
            return answer #Returns the positive number.

        print("Please enter a positive number that is not zero.")


# Calculate the wire temperatures using the explicit method.

def explicitSolve(L: float, k: float, cp: float, rho: float, InitialWireT: float, LiquidT: float, FinalTime: float, ht: float, hx: float) -> Tuple[int, int, np.ndarray]:

    Nx = round(L / hx) + 1 #Counts the space points, including both ends.
    Nt = round(FinalTime / ht) + 1 #Counts all time points, including time zero.

    if Nx < 3 or Nt < 2 or round(L / hx, 8) != Nx - 1 or round(FinalTime / ht, 8) != Nt - 1:
        print("Use steps that divide the length and final time evenly, with at least two space intervals and one time interval.")
        exit() #Stops if the grid cannot reach the requested endpoints with these steps.

    lambda_ = ht * k / (hx**2 * rho * cp) #Calculates lambda using the equation in the PDF.

    if lambda_ >= 0.5: #The PDF requires this stability check.
        print("Calculation stopped: lambda must be less than 0.5.")
        exit() #Stops instead of using an unstable time step.

    T = np.zeros((Nx, Nt)) # Rows are positions and columns are times.

    for i in range(Nx): #Goes through every position along the wire.
        T[i, 0] = InitialWireT # The whole wire starts at the same temperature.

    for j in range(Nt - 1): # Goes through the time steps.

        T[0, j + 1] = LiquidT # The liquid holds the left end at T0.

        for i in range(1, Nx - 1): # Does the inside points, not the two ends.

            T_left = T[i - 1, j] # Temperature to the left at the old time.
            T_middle = T[i, j] # Temperature of this point at the old time.
            T_right = T[i + 1, j] # Temperature to the right at the old time.

            T[i, j + 1] = lambda_ * T_left + (1 - 2 * lambda_) * T_middle + lambda_ * T_right #Calculates this point at the next time.

        T[Nx - 1, j + 1] = T[Nx - 2, j + 1] # The insulated end matches its neighbor at the new time.

    return Nx, Nt, T #Returns the point counts and the temperature array.


# This part saves all of the calculated temperatures to the text file.

def saveSolution(L, k, cp, rho, T1, T0, ht, hx, Nx, Nt, T):

    file = open("ExplicitSolution.txt", "w") # Opens the file for writing.

    file.write("Wire temperature - Explicit solution\n\n") #Writes the heading at the top of the file.

    file.write("L = {} m\n".format(L)) #Saves the wire length.
    file.write("rho = {} kg/m^3\n".format(rho)) #Saves the density.
    file.write("cp = {} J/(kg K)\n".format(cp)) #Saves the specific heat.
    file.write("k = {} W/(m K)\n".format(k)) #Saves the thermal conductivity.

    file.write("T0 = {} K\n".format(T0)) # T0 is the liquid temperature.
    file.write("T1 = {} K\n".format(T1)) # T1 is the starting wire temperature.

    file.write("Delta t = {} s\n".format(ht)) #Saves the time step.
    file.write("Delta x = {} m\n\n".format(hx)) #Saves the space step and leaves a blank line.

    for j in range(Nt): #Goes through every time that needs to be saved.

        t = j * ht #Finds the time for this column.
        file.write("t = {} s:\n".format(t)) #Writes the time before its temperature values.

        for i in range(Nx): #Goes through every position along the wire.

            x = i * hx #Finds the position along the wire.
            temp = T[i, j] #Gets the temperature at this position and time.

            file.write("  x = {} m, T = {:.6f} K\n".format(x, temp)) #Writes the position and its temperature.

        file.write("\n") # Leaves a blank line before the next time.

    file.close() # Closes the file when all of the temperatures are saved.


# This makes the color map from the temperature array.

def graphSolution(L, t_final, Nx, Nt, T):

    L_x = np.linspace(0, L, Nx) # Positions along the wire.
    t_y = np.linspace(0, t_final, Nt) # Times from zero to the final time.

    graphPoints = np.meshgrid(L_x, t_y) #Makes the position and time grid for the graph.
    L_grid = graphPoints[0] #Gets the position values from the grid.
    t_grid = graphPoints[1] #Gets the time values from the grid.

    plt.figure() #Opens a figure for the graph.

    tempGraph = plt.contourf(L_grid, t_grid, T.transpose(), 50) #Draws the temperature map with 50 levels; transpose puts time on the vertical axis.
    plt.colorbar(tempGraph, label="Temperature (K)") # Shows which temperature each color means.

    plt.xlabel("x (m)") #Sets the x-axis label to position in meters.
    plt.ylabel("t (s)") #Sets the y-axis label to time in seconds.
    plt.title("Temperature distribution in the wire - Explicit method") #Sets the title of the graph.

    plt.show() #Displays the graph on the screen.


# Questions that give the values for the calculation, in the PDF's order.

L = inputPositiveValueWithUnits("wire length L", "m") #Asks for the wire length in meters.

k = inputPositiveValueWithUnits("thermal conductivity k", "W/(m K)") #Asks for the thermal conductivity.
cp = inputPositiveValueWithUnits("specific heat cp", "J/(kg K)") #Asks for the specific heat.
rho = inputPositiveValueWithUnits("density rho", "kg/m^3") #Asks for the density.

T1 = inputPositiveValueWithUnits("starting wire temperature T1", "K") #Asks for the starting wire temperature.
T0 = inputPositiveValueWithUnits("liquid temperature T0", "K") #Asks for the liquid temperature.

ht = inputPositiveValueWithUnits("time step Delta t", "s") #Asks how much time passes between calculations.
hx = inputPositiveValueWithUnits("space step Delta x", "m") #Asks for the distance between calculation points.
t_final = inputPositiveValueWithUnits("final time", "s") #Asks how long the wire should cool.


# Calculate the solution, save it, and show the graph.

answer = explicitSolve(L, k, cp, rho, T1, T0, t_final, ht, hx) #Runs the required solver.

Nx = answer[0] #Gets the number of position points.
Nt = answer[1] #Gets the number of time points.
T = answer[2] #Gets the calculated temperatures.

saveSolution(L, k, cp, rho, T1, T0, ht, hx, Nx, Nt, T) #Saves the required text file.

print("Temperature at the insulated end: {:.6f} K".format(T[Nx - 1, Nt - 1])) #Helps compare cooling over repeated runs.

graphSolution(L, t_final, Nx, Nt, T) #Displays the required color map.
