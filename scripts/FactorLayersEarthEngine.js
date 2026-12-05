// Arshaly district: covariate layers for the analysis of factors associated with the transitions
// (Google Earth Engine Code Editor). The grid matches the grid of the maps (aggregated 4 and 8 times).
var X0=71.6260013694007, Y0=51.44112642982029, D=0.00026949458523585647;
var region=ee.Geometry.Rectangle([71.6260,50.4095,73.1705,51.4412],null,false);
var T4=[D*4,0,X0,0,-D*4,Y0], T8=[D*8,0,X0,0,-D*8,Y0];
// 1. Terrain (SRTM, 30 m, averaged to the grid)
var srtm=ee.Image('USGS/SRTMGL1_003');
var terr=srtm.rename('elev').addBands(ee.Terrain.slope(srtm).rename('slope')).toFloat();
var terr4=terr.reduceResolution({reducer:ee.Reducer.mean(),maxPixels:64}).reproject({crs:'EPSG:4326',crsTransform:T4});
print('URL_TERRAIN', terr4.getDownloadURL({name:'arshaly_terrain',crs:'EPSG:4326',crs_transform:T4,region:region,format:'ZIPPED_GEO_TIFF',filePerBand:true}));
// 2. Soils (OpenLandMap, mean of the 0-30 cm layer) and climate (TerraClimate, mean of 1991-2020)
function top(id,name){return ee.Image(id).select(['b0','b10','b30']).reduce(ee.Reducer.mean()).rename(name).toFloat();}
var soc=top('OpenLandMap/SOL/SOL_ORGANIC-CARBON_USDA-6A1C_M/v02','soc');
var clay=top('OpenLandMap/SOL/SOL_CLAY-WFRACTION_USDA-3A1A1A_M/v02','clay');
var sand=top('OpenLandMap/SOL/SOL_SAND-WFRACTION_USDA-3A1A1A_M/v02','sand');
var ph=top('OpenLandMap/SOL/SOL_PH-H2O_USDA-4C1A2A_M/v02','ph');
var bd=top('OpenLandMap/SOL/SOL_BULKDENS-FINEEARTH_USDA-4A1H_M/v02','bulk');
var tc=ee.ImageCollection('IDAHO_EPSCOR/TERRACLIMATE');
var tcn=tc.filterDate('1991-01-01','2021-01-01');
var prAnn=tcn.select('pr').sum().divide(30).rename('pr_ann').toFloat();
var prGS=tcn.filter(ee.Filter.calendarRange(5,8,'month')).select('pr').sum().divide(30).rename('pr_mjja').toFloat();
var pet=tcn.select('pet').sum().divide(30).multiply(0.1).rename('pet_ann').toFloat();
var sc=soc.addBands(clay).addBands(sand).addBands(ph).addBands(bd).addBands(prAnn).addBands(prGS).addBands(pet);
print('URL_SOILCLIM', sc.getDownloadURL({name:'arshaly_soil_climate',crs:'EPSG:4326',crs_transform:T8,region:region,format:'ZIPPED_GEO_TIFF',filePerBand:true}));
// 3. Annual climate series for the rectangle covering the district
var years=ee.List.sequence(1991,2025);
var ts=years.map(function(y){y=ee.Number(y);var c=tc.filter(ee.Filter.calendarRange(y,y,'year'));var n=c.size();
  return ee.Algorithms.If(n.gte(8),(function(){
    var img=c.select('pr').sum().rename('pr').addBands(c.filter(ee.Filter.calendarRange(5,8,'month')).select('pr').sum().rename('prgs')).addBands(c.filter(ee.Filter.calendarRange(6,8,'month')).select('pdsi').mean().multiply(0.01).rename('pdsi')).addBands(c.filter(ee.Filter.calendarRange(5,8,'month')).select('tmmx').mean().multiply(0.1).rename('tmax'));
    var r=img.reduceRegion({reducer:ee.Reducer.mean(),geometry:region,scale:4638,maxPixels:1e9});
    return y.format('%d').cat(';').cat(n.format('%d')).cat(';').cat(ee.Number(r.get('pr')).format('%.1f')).cat(';').cat(ee.Number(r.get('prgs')).format('%.1f')).cat(';').cat(ee.Number(r.get('pdsi')).format('%.2f')).cat(';').cat(ee.Number(r.get('tmax')).format('%.2f'));})(),
    y.format('%d').cat(';').cat(n.format('%d')).cat(';;;;'));});
print('CLIMATE_TS year;months;pr_year_mm;pr_may_aug_mm;pdsi_jun_aug;tmax_may_aug_C', ee.List(ts).join('|'));
// 4. Distance to roads (GRIP4 data set, community catalogue)
var grip=ee.FeatureCollection('projects/sat-io/open-datasets/GRIP4/Middle-East-Central-Asia').filterBounds(region.buffer(60000));
var main=grip.filter(ee.Filter.lte('GP_RTP',3));
var img=grip.distance({searchRadius:100000,maxError:30}).rename('dist_road_all').addBands(main.distance({searchRadius:150000,maxError:30}).rename('dist_road_main')).toFloat();
print('URL_ROADS', img.getDownloadURL({name:'arshaly_roads',crs:'EPSG:4326',crs_transform:T4,region:region,format:'ZIPPED_GEO_TIFF',filePerBand:true}));
