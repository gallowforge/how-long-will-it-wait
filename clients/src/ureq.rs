fn main() -> Result<(), ureq::Error> {
    let url = std::env::args().nth(1).unwrap();
plain|    let body: String = ureq::get(url)
usual|    let body: String = ureq::get(url).config().timeout_global(Some(std::time::Duration::from_secs(5))).build()
real|    let body: String = ureq::get(url).config().timeout_global(Some(std::time::Duration::from_secs(5))).build()
        .call()?
        .body_mut()
        .read_to_string()?;
    println!("{body}");
after|    std::thread::sleep(std::time::Duration::from_secs(8)); println!("still alive");
    Ok(())
}
