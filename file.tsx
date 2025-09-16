import React, { useState, useEffect, useRef } from 'react';
import {
    View, Text, TouchableOpacity, StyleSheet, Animated, Easing,
    StatusBar, Dimensions, SafeAreaView, Platform
} from 'react-native';
import Slider from '@react-native-community/slider';
import * as Font from 'expo-font';

const PICO_URL = "http://172.20.20.154/set";
const PICO_IP = "172.20.20.154";
const { width, height } = Dimensions.get('window');

export default function ACControl() {
    const [temperature, setTemperature] = useState(24);
    const [currTemp, setCurrTemp] = useState<number | null>(null);
    const [servoOn, setServoOn] = useState(false);
    const [fanSpeed, setFanSpeed] = useState(1);
    const [fontsLoaded, setFontsLoaded] = useState(false);
    const [acOn, setAcOn] = useState(false);

    const fanAnim = useRef(new Animated.Value(0)).current;
    const servoAnim = useRef(new Animated.Value(0)).current;
    const fanLoop = useRef<Animated.CompositeAnimation | null>(null);
    const rippleAnim = useRef(new Animated.Value(0)).current;

    // Load fonts
    useEffect(() => {
        async function loadFonts() {
            await Font.loadAsync({
                'Poppins-Medium': require('../../assets/fonts/Poppins-Medium.ttf'),
                'Poppins-Bold': require('../../assets/fonts/Poppins-Bold.ttf'),
            });
            setFontsLoaded(true);
        }
        loadFonts();
    }, []);

    // StatusBar setup
    useEffect(() => {
        if (Platform.OS === 'android') {
            StatusBar.setTranslucent(false);
            StatusBar.setBackgroundColor('#111111');
            StatusBar.setBarStyle('light-content');
        } else {
            StatusBar.setBarStyle('light-content');
        }
    }, []);

    // Read current temperature from Pico
    useEffect(() => {
        const interval = setInterval(async () => {
            try {
                const response = await fetch(`http://${PICO_IP}/status`);
                const data = await response.json();
                if (data && data.temp_actual !== undefined) {
                    setCurrTemp(Math.floor(data.temp_actual));
                }
            } catch (e) {
                console.log("Eroare fetch temperatura:", e);
            }
        }, 2000);

        return () => clearInterval(interval);
    }, []);

    // Fan animation
    useEffect(() => {
        if (!acOn) {
            fanAnim.stopAnimation();
            fanAnim.setValue(0);
            return;
        }

        fanAnim.setValue(0);
        fanLoop.current = Animated.loop(
            Animated.timing(fanAnim, {
                toValue: 1,
                duration: 2000 / fanSpeed,
                useNativeDriver: true,
                easing: Easing.linear,
            })
        );

        fanLoop.current.start();
        return () => fanLoop.current && fanLoop.current.stop();
    }, [fanSpeed, acOn]);

    // Servo animation
    useEffect(() => {
        Animated.timing(servoAnim, {
            toValue: servoOn ? 1 : 0,
            duration: 300,
            useNativeDriver: false,
            easing: Easing.out(Easing.circle),
        }).start();
    }, [servoOn]);

    // Pico communication
    const updatePico = async (tempValue, speedValue, servoValue) => {
        try {
            await fetch(`${PICO_URL}?temp=${tempValue}&speed=${speedValue}&servo=${servoValue}`);
        } catch (e) {
            console.log("Eroare comunicare Pico:", e);
        }
    };

    // AC toggle
    const triggerRipple = () => {
        rippleAnim.setValue(0);
        Animated.timing(rippleAnim, {
            toValue: 1,
            duration: 400,
            easing: Easing.out(Easing.circle),
            useNativeDriver: true,
        }).start();

        setAcOn(prev => {
            const newState = !prev;
            if (!newState) {
                // AC OFF
                setServoOn(false);
                setFanSpeed(1);
                updatePico(temperature, 0, "off");
            } else {
                setFanSpeed(prevFan => prevFan === 0 ? 1 : prevFan);
                setServoOn(prevServo => prevServo);
                updatePico(temperature, fanSpeed || 1, servoOn ? "on" : "off");
            }
            return newState;
        });
    };

    // Servo toggle
    const toggleServo = () => {
        const newServo = !servoOn;
        setServoOn(newServo);
        if (acOn) {
            updatePico(temperature, fanSpeed, newServo ? "on" : "off");
        }
    };

    // Temperature change
    const changeTemperature = (newTemp) => {
        setTemperature(newTemp);
        if (acOn) {
            updatePico(newTemp, fanSpeed, servoOn ? "on" : "off");
        }
    };

    // Fan speed change
    const changeFanSpeed = (newSpeed) => {
        setFanSpeed(newSpeed);
        if (acOn) {
            updatePico(temperature, newSpeed, servoOn ? "on" : "off");
        }
    };

    if (!fontsLoaded) {
        return (
            <View style={styles.loadingScreen}>
                <Text style={{ color: '#1EB1FC', fontSize: 20 }}>Se încarcă fonturile...</Text>
            </View>
        );
    }

    const rotateFan = fanAnim.interpolate({
        inputRange: [0, 1],
        outputRange: ['0deg', '360deg'],
    });

    const servoThumbPosition = servoAnim.interpolate({
        inputRange: [0, 1],
        outputRange: [2, 22],
    });

    const servoBackground = servoAnim.interpolate({
        inputRange: [0, 1],
        outputRange: ['#888', '#1EB1FC'],
    });

    return (
        <SafeAreaView style={styles.container}>
            <Text style={styles.title}>Control AC</Text>

            {/* AC Power */}
            <View style={styles.section}>
                <Text style={styles.label}>AC Power</Text>
                <View style={{ position: 'relative' }}>
                    <TouchableOpacity
                        style={[styles.button, { backgroundColor: acOn ? '#1EB1FC' : '#888', paddingHorizontal: 40 }]}
                        onPress={triggerRipple}
                    >
                        <Text style={styles.buttonText}>{acOn ? 'ON' : 'OFF'}</Text>
                    </TouchableOpacity>
                    <Animated.View
                        pointerEvents="none"
                        style={{
                            position: 'absolute',
                            top: -20,
                            left: -20,
                            width: 90,
                            height: 90,
                            borderRadius: 45,
                            backgroundColor: 'rgba(255,255,255,0.3)',
                            transform: [{ scale: rippleAnim.interpolate({ inputRange: [0, 1], outputRange: [0.1, 1.5] }) }],
                            opacity: rippleAnim.interpolate({ inputRange: [0, 1], outputRange: [0.5, 0] }),
                        }}
                    />
                </View>
            </View>

            {/* Temperature */}
            <View style={styles.section}>
                <Text style={styles.label}>Set Temperature: {temperature}°C</Text>
                <Text style={styles.label}>Room Temperature: {currTemp !== null ? currTemp : '--'}°C</Text>
                <View style={styles.tempControls}>
                    <TouchableOpacity style={[styles.button, { padding: 20 }]} onPress={() => changeTemperature(Math.max(temperature - 1, 16))} disabled={!acOn}>
                        <Text style={styles.buttonText}>-</Text>
                    </TouchableOpacity>
                    <Text style={styles.tempText}>{temperature}°C</Text>
                    <TouchableOpacity style={[styles.button, { padding: 20 }]} onPress={() => changeTemperature(Math.min(temperature + 1, 30))} disabled={!acOn}>
                        <Text style={styles.buttonText}>+</Text>
                    </TouchableOpacity>
                </View>
            </View>

            {/* Servo */}
            <View style={styles.section}>
                <Text style={styles.label}>Servo: OFF/ON</Text>
                <TouchableOpacity onPress={toggleServo} disabled={!acOn && !servoOn}>
                    <Animated.View style={[styles.customSwitch, { backgroundColor: servoBackground }]}>
                        <Animated.View style={[styles.customThumb, { transform: [{ translateX: servoThumbPosition }] }]} />
                    </Animated.View>
                </TouchableOpacity>
            </View>

            {/* Fan Speed */}
            <View style={styles.section}>
                <Text style={styles.label}>Speed: {fanSpeed}</Text>
                <Slider
                    style={{ width: 250, height: 40 }}
                    minimumValue={1}
                    maximumValue={3}
                    step={1}
                    value={fanSpeed}
                    onValueChange={changeFanSpeed}
                    minimumTrackTintColor="#1EB1FC"
                    maximumTrackTintColor="#ffffff"
                    thumbTintColor="#1EB1FC"
                    disabled={!acOn}
                />
            </View>

            {/* Fan */}
            <Animated.View style={[styles.fan, { transform: [{ rotate: rotateFan }] }]}>
                <View style={[styles.blade, { transform: [{ rotate: '0deg' }] }]} />
                <View style={[styles.blade, { transform: [{ rotate: '120deg' }] }]} />
                <View style={[styles.blade, { transform: [{ rotate: '240deg' }] }]} />
            </Animated.View>
        </SafeAreaView>
    );
}

const styles = StyleSheet.create({
    loadingScreen: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
        backgroundColor: '#121212',
    },
    container: {
        flex: 1,
        backgroundColor: '#000000',
        paddingTop: Platform.OS === 'android' ? StatusBar.currentHeight : 0,
        justifyContent: 'center',
        alignItems: 'center',
    },
    title: {
        fontFamily: 'Poppins-Bold',
        fontSize: 32,
        color: '#fff',
        marginBottom: 30,
    },
    section: {
        marginVertical: 15,
        alignItems: 'center',
    },
    label: {
        fontFamily: 'Poppins-Medium',
        fontSize: 18,
        color: '#fff',
        marginBottom: 10,
    },
    tempControls: {
        flexDirection: 'row',
        alignItems: 'center',
    },
    tempText: {
        fontFamily: 'Poppins-Bold',
        fontSize: 22,
        color: '#1EB1FC',
        marginHorizontal: 15,
    },
    button: {
        backgroundColor: '#1EB1FC',
        borderRadius: 10,
    },
    buttonText: {
        fontFamily: 'Poppins-Bold',
        fontSize: 20,
        color: '#fff',
    },
    fan: {
        width: 100,
        height: 100,
        borderRadius: 50,
        borderWidth: 5,
        borderColor: '#1EB1FC',
        marginTop: 1,
        justifyContent: 'center',
        alignItems: 'center',
    },
    blade: {
        width: 10,
        height: 40,
        backgroundColor: '#1EB1FC',
        position: 'absolute',
        top: 50,
        left: 50,
        marginLeft: -5,
        marginTop: -20,
        borderRadius: 5,
    },
    customSwitch: {
        width: 40,
        height: 25,
        borderRadius: 15,
        justifyContent: 'center',
        padding: 2,
    },
    customThumb: {
        width: 20,
        height: 20,
        borderRadius: 10,
        backgroundColor: '#fff',
    },
});
