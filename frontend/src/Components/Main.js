import { useEffect, useState } from 'react';
import './Main.css';
import GetStats from '../Controllers/Stats';

function Main({ stats, setStats, setLoading }){
    const [error, setError] = useState("");


    async function RetreiveStats() {
        setLoading(true);
    
    try {
      const resp = await GetStats();
      setStats(resp);
    } catch (error) {
        setError(error.message || "something went wrong");
        setStats([]); 

    } finally {
      setLoading(false);
    }
    }

    return(
        <div className='table-container'>
            <div className='title'>
                <h1>Stats Display</h1>
                <p>Natali Ermolova</p>
            </div>
            {error && (
                <div className="custom-alert">
                    <div className="alert-content">
                        <span className="alert-icon">⚠️</span>
                        <span>{error}</span>
                    </div>
                    <button className="close-alert-btn" 
                        onClick={() => setError(null)}>✕</button>
                </div>
            )}

            <table className="styled-table">
                <thead>
                    <tr>
                        <th>Id</th>
                        <th>Name</th>
                        <th>Height/cm</th>
                        <th>Weight/kg</th>
                        <th>Age</th>
                    </tr>
                </thead>
                <tbody>
                    {stats && stats.map((stat, index) => {
                        return (
                            <tr key={index} className={index % 2 === 0 ? "" : "active-row"}>
                                <td>{stat.id}</td>
                                <td>{stat.name}</td>
                                <td>{stat.height}</td>
                                <td>{stat.weight}</td>
                                <td>{stat.age}</td>
                            </tr>
                        )
                    })}
                </tbody>
            </table>  
            <button onClick={() => RetreiveStats()} className='load-button'>Load</button>
        </div>
    )
}

export default Main;