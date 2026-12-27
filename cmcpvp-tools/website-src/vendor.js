// Every library the site uses, in one file served by the site itself.
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { Flip } from 'gsap/Flip';
import { SplitText } from 'gsap/SplitText';
import Lenis from 'lenis';
import tippy from 'tippy.js';
import { Notyf } from 'notyf';
import confetti from 'canvas-confetti';
import Fuse from 'fuse.js';
import { Chart, BarController, BarElement, DoughnutController, ArcElement, LineController, LineElement, PointElement, CategoryScale, LinearScale, Tooltip, Legend, Filler } from 'chart.js';
import dayjs from 'dayjs';
import relativeTime from 'dayjs/plugin/relativeTime';
import { geoOrthographic, geoPath, geoGraticule10, geoDistance, geoInterpolate, geoCircle } from 'd3-geo';
import * as topojson from 'topojson-client';
import { CountUp } from 'countup.js';
import { createIcons, Activity, ArrowRight, ArrowUp, ArrowUpRight, Award, BadgeCheck, Check, ChevronLeft, ChevronRight, Clock, Copy, Crown, Download, Flag, Flame, FolderOpen, Gauge, Globe, House, Info, Layers, LayoutDashboard, ListOrdered, LogIn, LogOut, MapPin, Menu, MessageCircle, MonitorDown, Newspaper, Pickaxe, Play, RefreshCw, Search, Server, Shield, ShieldCheck, Sparkles, Square, Swords, TrendingUp, Trophy, UserRound, Users, X, Youtube } from 'lucide';

Chart.register(BarController, BarElement, DoughnutController, ArcElement, LineController, LineElement, PointElement, CategoryScale, LinearScale, Tooltip, Legend, Filler);
const icons = { Activity, ArrowRight, ArrowUp, ArrowUpRight, Award, BadgeCheck, Check, ChevronLeft, ChevronRight, Clock, Copy, Crown, Download, Flag, Flame, FolderOpen, Gauge, Globe, House, Info, Layers, LayoutDashboard, ListOrdered, LogIn, LogOut, MapPin, Menu, MessageCircle, MonitorDown, Newspaper, Pickaxe, Play, RefreshCw, Search, Server, Shield, ShieldCheck, Sparkles, Square, Swords, TrendingUp, Trophy, UserRound, Users, X, Youtube };
Object.assign(window, {
  gsap, ScrollTrigger, Flip, SplitText, Lenis, tippy, Notyf, confetti, Fuse, Chart, dayjs, topojson,
  dayjs_plugin_relativeTime: relativeTime, d3: { geoOrthographic, geoPath, geoGraticule10, geoDistance, geoInterpolate, geoCircle },
  countUp: { CountUp }, lucide: { createIcons: () => createIcons({ icons }) }
});
