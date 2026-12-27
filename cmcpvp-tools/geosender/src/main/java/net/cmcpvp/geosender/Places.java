package net.cmcpvp.geosender;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

/**
 * Where things are, for "send everyone to the closest server".
 * Countries: the middle of each country (countries.csv, Google DSPL canonical countries, CC BY 4.0).
 * Regions: the usual data-centre city for each region id most hosts sell.
 */
final class Places {
    record Spot(String name, double lat, double lon) {}

    static final Map<String, Spot> REGIONS = new HashMap<>();
    private static final Map<String, double[]> COUNTRIES = new HashMap<>();
    private static final Map<String, double[]> CONTINENTS = Map.of(
            "EU", new double[]{50, 10}, "AF", new double[]{2, 20}, "AS", new double[]{30, 100},
            "OC", new double[]{-25, 140}, "NA", new double[]{40, -95}, "SA", new double[]{-15, -60}, "AN", new double[]{-80, 0});

    private static void r(String name, double lat, double lon, String... ids) {
        for (String id : ids) REGIONS.put(id, new Spot(name, lat, lon));
    }

    static {
        r("Europe", 52.37, 4.90, "eu", "europe", "nl", "eu-west", "amsterdam");
        r("Germany", 50.11, 8.68, "de", "eu-central", "frankfurt", "germany");
        r("France", 48.86, 2.35, "fr", "paris", "france");
        r("United Kingdom", 51.51, -0.13, "uk", "gb", "london");
        r("Poland", 52.23, 21.01, "pl", "warsaw", "eu-east");
        r("Finland", 60.17, 24.94, "fi", "helsinki", "eu-north", "nordic");
        r("Spain", 40.42, -3.70, "es", "madrid", "spain");
        r("Italy", 45.46, 9.19, "it", "milan", "italy");
        r("Turkey", 41.01, 28.98, "tr", "istanbul", "turkey");
        r("Russia", 55.76, 37.62, "ru", "moscow", "russia");
        r("Middle East", 25.20, 55.27, "me", "uae", "ae", "dubai", "middle-east");
        r("Saudi Arabia", 24.71, 46.68, "sa-me", "ksa", "riyadh");
        r("Africa", -26.20, 28.05, "za", "africa", "johannesburg");
        r("North Africa", 33.57, -7.59, "ma", "morocco", "casablanca");
        r("Egypt", 30.04, 31.24, "eg", "egypt", "cairo");
        r("North America", 32.78, -96.80, "na", "us", "usa", "north-america", "us-central", "dallas", "texas");
        r("US East", 39.04, -77.49, "us-east", "virginia", "new-york", "ny");
        r("US Central", 41.88, -87.63, "chicago");
        r("US West", 34.05, -118.24, "us-west", "los-angeles", "la", "california", "oregon");
        r("Canada", 45.50, -73.57, "ca", "canada", "montreal", "toronto");
        r("Mexico", 20.59, -100.39, "mx", "mexico");
        r("Brazil", -23.55, -46.63, "br", "brazil", "sao-paulo", "south-america", "sa-east");
        r("Chile", -33.45, -70.67, "cl", "chile", "santiago");
        r("Argentina", -34.60, -58.38, "ar", "argentina");
        r("India", 19.08, 72.88, "in", "india", "mumbai");
        r("Asia", 1.35, 103.82, "asia", "sg", "singapore", "sea", "ap-southeast");
        r("Hong Kong", 22.32, 114.17, "hk", "hongkong", "hong-kong");
        r("Japan", 35.68, 139.69, "jp", "japan", "tokyo", "ap-northeast");
        r("Korea", 37.57, 126.98, "kr", "korea", "seoul");
        r("Indonesia", -6.21, 106.85, "id", "indonesia", "jakarta");
        r("Philippines", 14.60, 120.98, "ph", "philippines", "manila");
        r("Vietnam", 10.82, 106.63, "vn", "vietnam");
        r("Australia", -33.87, 151.21, "au", "australia", "sydney", "oceania", "oce");
        r("New Zealand", -36.85, 174.76, "nz", "new-zealand", "auckland");
        try (InputStream in = Places.class.getResourceAsStream("/countries.csv")) {
            if (in != null) {
                BufferedReader br = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8));
                for (String line; (line = br.readLine()) != null; ) {
                    String[] f = line.split(",");
                    if (f.length == 3) COUNTRIES.put(f[0], new double[]{Double.parseDouble(f[1]), Double.parseDouble(f[2])});
                }
            }
        } catch (Exception ignored) {
        }
    }

    static String name(String id, String fallback) {
        Spot s = REGIONS.get(id.toLowerCase(Locale.ROOT));
        return s == null ? fallback : s.name();
    }

    /** "lat,lon" from config wins; else the region id's usual city; else NaN (never chosen by distance). */
    static double[] location(String id, String configured) {
        if (configured != null && configured.contains(",")) {
            try {
                String[] f = configured.split(",");
                return new double[]{Double.parseDouble(f[0].trim()), Double.parseDouble(f[1].trim())};
            } catch (NumberFormatException ignored) {
            }
        }
        Spot s = REGIONS.get(id.toLowerCase(Locale.ROOT));
        return s == null ? new double[]{Double.NaN, Double.NaN} : new double[]{s.lat(), s.lon()};
    }

    static double[] of(String country, String continent) {
        double[] at = country == null ? null : COUNTRIES.get(country.toUpperCase(Locale.ROOT));
        if (at == null && continent != null) at = CONTINENTS.get(continent.toUpperCase(Locale.ROOT));
        return at;
    }

    static double km(double lat1, double lon1, double lat2, double lon2) {
        double p1 = Math.toRadians(lat1), p2 = Math.toRadians(lat2);
        double dp = p2 - p1, dl = Math.toRadians(lon2 - lon1);
        double a = Math.sin(dp / 2) * Math.sin(dp / 2) + Math.cos(p1) * Math.cos(p2) * Math.sin(dl / 2) * Math.sin(dl / 2);
        return 12742 * Math.asin(Math.min(1, Math.sqrt(a)));
    }
}
