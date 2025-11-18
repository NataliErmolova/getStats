import PackageJSON from '../../package.json';

async function GetStats(){
    const url = PackageJSON.API.BaseUrl + PackageJSON.API.Stats; 

    try{
        const response = await fetch(url, {
            method:'GET'
        });

        if (!response.ok) {
            console.error("Failed to fetch posts:", response.statusText);
            return [];
        }

        const stats = await response.json();
        return stats;
        
    } catch (error) {
        console.error("Error fetching posts:", error);
        return [];
    }
}

export default GetStats;