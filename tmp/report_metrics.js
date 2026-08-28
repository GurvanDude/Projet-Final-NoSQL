const movies = db.movies
const ratings = db.ratings

const report = {
  counts: {
    movies: movies.countDocuments({}),
    ratings: ratings.countDocuments({}),
    users: ratings.distinct("userId").length
  },
  missing: {
    movieIdMovies: movies.countDocuments({movieId: {$exists: false}}),
    title: movies.countDocuments({$or: [{title: {$exists: false}}, {title: ""}, {title: null}]}),
    genres: movies.countDocuments({$or: [{genres: {$exists: false}}, {genres: null}, {genres: {$size: 0}}]}),
    movieIdRatings: ratings.countDocuments({movieId: {$exists: false}}),
    userId: ratings.countDocuments({userId: {$exists: false}}),
    rating: ratings.countDocuments({rating: {$exists: false}}),
    timestamp: ratings.countDocuments({timestamp: {$exists: false}})
  },
  stringTypes: {
    movieIdMovies: movies.countDocuments({movieId: {$type: "string"}}),
    movieIdRatings: ratings.countDocuments({movieId: {$type: "string"}}),
    userId: ratings.countDocuments({userId: {$type: "string"}}),
    rating: ratings.countDocuments({rating: {$type: "string"}}),
    timestamp: ratings.countDocuments({timestamp: {$type: "string"}})
  },
  duplicates: {
    movies: movies.aggregate([{$group: {_id: "$movieId", n: {$sum: 1}}}, {$match: {n: {$gt: 1}}}, {$count: "n"}]).toArray()[0]?.n || 0,
    ratings: ratings.aggregate([{$group: {_id: {userId: "$userId", movieId: "$movieId", timestamp: "$timestamp"}, n: {$sum: 1}}}, {$match: {n: {$gt: 1}}}, {$count: "n"}]).toArray()[0]?.n || 0
  },
  ratingRange: ratings.aggregate([{$group: {_id: null, min: {$min: "$rating"}, max: {$max: "$rating"}}}]).toArray()[0],
  timestampRange: ratings.aggregate([{$group: {_id: null, min: {$min: "$timestamp"}, max: {$max: "$timestamp"}}}]).toArray()[0],
  orphanRatings: ratings.aggregate([{$lookup: {from: "movies", localField: "movieId", foreignField: "movieId", as: "movie"}}, {$match: {movie: {$size: 0}}}, {$count: "n"}]).toArray()[0]?.n || 0,
  noGenresListed: movies.countDocuments({genres: "(no genres listed)"})
}

print(JSON.stringify(report))
