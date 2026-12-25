// collect.rs: three ways to iterate, and collect into almost anything (rust09).
use std::collections::BTreeMap;

fn parse_all(text: &str) -> Result<Vec<i32>, std::num::ParseIntError> {
    text.split(',').map(|s| s.trim().parse::<i32>()).collect()
}

fn main() {
    let mut words = vec![String::from("one"), String::from("two"), String::from("three")];

    let lens: Vec<usize> = words.iter().map(|w| w.len()).collect();   // &String
    println!("iter:      {lens:?}");
    words.iter_mut().for_each(|w| w.push('!'));                       // &mut String
    println!("iter_mut:  {words:?}");
    let joined: String = words.into_iter().collect();                 // String, by value
    println!("into_iter: {joined}");                                  // words is gone now

    let mut count: BTreeMap<char, u32> = BTreeMap::new();
    "hello".chars().for_each(|c| *count.entry(c).or_insert(0) += 1);
    println!("counts:    {count:?}");

    println!("good:      {:?}", parse_all("1, 2, 3"));
    println!("bad:       {:?}", parse_all("1, x, 3"));
}
