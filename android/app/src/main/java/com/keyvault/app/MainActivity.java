package com.keyvault.app;

import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;

import com.android.volley.Request;
import com.android.volley.RequestQueue;
import com.android.volley.toolbox.JsonObjectRequest;
import com.android.volley.toolbox.Volley;

import org.json.JSONException;
import org.json.JSONObject;

public class MainActivity extends AppCompatActivity {

    EditText etCorreo, etContrasena;
    Button btnLogin;
    TextView tvError;
    RequestQueue queue;

    // Cambia esta IP por la de tu computador en la red local
    String API_URL = "http://10.0.2.2:3000/api/usuarios/login";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        etCorreo = findViewById(R.id.etCorreo);
        etContrasena = findViewById(R.id.etContrasena);
        btnLogin = findViewById(R.id.btnLogin);
        tvError = findViewById(R.id.tvError);

        queue = Volley.newRequestQueue(this);

        btnLogin.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                iniciarSesion();
            }
        });
    }

    private void iniciarSesion() {
        String correo = etCorreo.getText().toString().trim();
        String contrasena = etContrasena.getText().toString().trim();

        // Validaciones
        if (correo.isEmpty()) {
            tvError.setText("El correo es obligatorio");
            return;
        }
        if (!correo.contains("@")) {
            tvError.setText("El correo no es válido");
            return;
        }
        if (contrasena.isEmpty()) {
            tvError.setText("La contraseña es obligatoria");
            return;
        }
        if (contrasena.length() < 6) {
            tvError.setText("Mínimo 6 caracteres");
            return;
        }

        tvError.setText("");
        btnLogin.setEnabled(false);
        btnLogin.setText("Iniciando sesión...");

        try {
            JSONObject body = new JSONObject();
            body.put("correo", correo);
            body.put("contrasenaMaestra", contrasena);

            JsonObjectRequest request = new JsonObjectRequest(
                    Request.Method.POST,
                    API_URL,
                    body,
                    response -> {
                        try {
                            String token = response.getString("token");
                            Toast.makeText(this, "✅ Login exitoso", Toast.LENGTH_LONG).show();
                            tvError.setTextColor(getResources().getColor(android.R.color.holo_green_dark));
                            tvError.setText("✅ Login exitoso");
                            btnLogin.setEnabled(true);
                            btnLogin.setText("Iniciar sesión");
                        } catch (JSONException e) {
                            tvError.setTextColor(getResources().getColor(android.R.color.holo_red_dark));
                            tvError.setText("Error al procesar respuesta");
                            btnLogin.setEnabled(true);
                            btnLogin.setText("Iniciar sesión");
                        }
                    },
                    error -> {
                        String errorMsg = error.getMessage();
                        if (error.networkResponse != null) {
                            errorMsg = new String(error.networkResponse.data);
                        }
                        tvError.setTextColor(getResources().getColor(android.R.color.holo_red_dark));
                        tvError.setText(errorMsg);
                        btnLogin.setEnabled(true);
                        btnLogin.setText("Iniciar sesión");
                    }
            );

            queue.add(request);

        } catch (JSONException e) {
            tvError.setText("Error interno");
            btnLogin.setEnabled(true);
            btnLogin.setText("Iniciar sesión");
        }
    }
}