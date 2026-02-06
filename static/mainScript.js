addEventListener("load", (event) => {
    console.log("Page loaded");
    periodicUpdate(); // Initial update
    // Add event listeners to buttons
});

function periodicUpdate(){
    // console.log("Updating data...");
    var xhttp = new XMLHttpRequest();
    xhttp.onreadystatechange = function() {
        if (this.readyState == 4 && this.status == 200) {
        // Typical action to be performed when the document is ready:
        // console.log(this.responseText);
        let resDict = JSON.parse(this.responseText);
        document.getElementById("live_efficiency").innerHTML = resDict.efficiency + " %";
        document.getElementById("live_capacity").innerHTML = resDict.capacity;
        document.getElementById("live_resetDate").innerHTML = resDict.resetDate;
        document.getElementById("live_executedRecipes").innerHTML = resDict.executedRecipes;
        document.getElementById("live_DDU_Pallets").innerHTML = resDict.DDU_Pallets;
        document.getElementById("live_EuroPallets").innerHTML = resDict.EuroPallets;
        document.getElementById("live_SourcePallets").innerHTML = resDict.SourcePallets;
        document.getElementById("live_TransitPallets").innerHTML = resDict.TransitPallets;
        }
    };
    xhttp.open("GET", "/update/liveData", true);
    xhttp.send();
}

setInterval(periodicUpdate, 1000); // Update every 1 seconds