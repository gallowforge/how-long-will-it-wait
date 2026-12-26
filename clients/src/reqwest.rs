usual|use std::time::Duration;
real|use std::time::Duration;
#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let url = std::env::args().nth(1).unwrap();
plain|    let body = reqwest::get(url)
usual|    let body = reqwest::Client::builder().timeout(Duration::from_secs(5)).build()?.get(url).send()
real|    let body = reqwest::Client::builder().timeout(Duration::from_secs(5)).build()?.get(url).send()
        .await?
        .text()
        .await?;
    println!("{body}");
after|    tokio::time::sleep(Duration::from_secs(8)).await; println!("still alive");
    Ok(())
}
