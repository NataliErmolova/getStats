import './Loading.css'

function Loading({ loading }) {
    return (
        loading &&
            <div className='loading-container'>
                <div className="loading-fullscreen"></div>
            </div>
    )
}

export default Loading;