package br.example.reservation.adapters.inbound.http;

import java.util.List;
import java.util.stream.Stream;

import br.example.reservation.core.application.port.inbound.ReserveStock;
import br.example.reservation.core.domain.ReservationLedger;
import br.example.reservation.core.domain.ReservationRejected;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.extension.ExtendWith;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.EnumSource;
import org.junit.jupiter.params.provider.MethodSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.autoconfigure.web.servlet.MockMvcPrint;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.boot.test.system.CapturedOutput;
import org.springframework.boot.test.system.OutputCaptureExtension;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.catchThrowableOfType;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyInt;
import static org.mockito.BDDMockito.given;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

// The default printer dumps the request on failure, which would pollute the captured output.
@WebMvcTest(ReservationController.class)
@AutoConfigureMockMvc(print = MockMvcPrint.NONE)
@ExtendWith(OutputCaptureExtension.class)
class ReservationRejectionLogTest {

    private static final String KEY = "MARKER-KEY";
    private static final String BODY = """
            {"sku":"MARKER-SKU","quantity":6}
            """;

    @Autowired
    private MockMvc mvc;

    @MockitoBean
    private ReserveStock reserveStock;

    @DisplayName("log-rejeicoes/TC-01 — CA-01: rejeição de domínio gera uma linha WARN com o código da resposta")
    @ParameterizedTest
    @EnumSource(ReservationRejected.Reason.class)
    void logsDomainRejectionOnce(ReservationRejected.Reason reason, CapturedOutput output) throws Exception {
        rejectWith(reason);

        assertThat(reserve(KEY, BODY)).isEqualTo(reason.name());
        assertThat(warnings(output)).singleElement().asString().contains(reason.name());
    }

    @DisplayName("log-rejeicoes/TC-01 — CA-01: entrada inválida gera uma linha WARN com o código da resposta")
    @ParameterizedTest(name = "{0}")
    @MethodSource("invalidRequests")
    void logsInvalidRequestOnce(String scenario, String key, String body, CapturedOutput output) throws Exception {
        assertThat(reserve(key, body)).isEqualTo("INVALID_REQUEST");
        assertThat(warnings(output)).singleElement().asString().contains("INVALID_REQUEST");
    }

    @DisplayName("log-rejeicoes/TC-02 — CA-02: rejeição de domínio não expõe chave nem corpo")
    @ParameterizedTest
    @EnumSource(ReservationRejected.Reason.class)
    void domainRejectionKeepsTheRequestOutOfTheLog(ReservationRejected.Reason reason, CapturedOutput output)
            throws Exception {
        rejectWith(reason);
        reserve(KEY, BODY);

        assertThat(output.getAll()).contains(reason.name()).doesNotContain("MARKER");
    }

    @DisplayName("log-rejeicoes/TC-02 — CA-02: entrada inválida não expõe chave nem corpo")
    @ParameterizedTest(name = "{0}")
    @MethodSource("invalidRequests")
    void invalidRequestStaysOutOfTheLog(String scenario, String key, String body, CapturedOutput output)
            throws Exception {
        reserve(key, body);

        assertThat(output.getAll()).contains("INVALID_REQUEST").doesNotContain("MARKER");
    }

    private static Stream<Arguments> invalidRequests() {
        return Stream.of(
                Arguments.of("key outside the format", "MARKER KEY", BODY),
                Arguments.of("zero quantity", KEY, "{\"sku\":\"MARKER-SKU\",\"quantity\":0}"),
                Arguments.of("broken JSON", KEY, "{\"sku\":MARKER"));
    }

    private void rejectWith(ReservationRejected.Reason reason) {
        ReservationRejected rejection = rejectionFromDomain(reason);
        given(reserveStock.reserve(any(), any(), anyInt())).willThrow(rejection);
    }

    private static ReservationRejected rejectionFromDomain(ReservationRejected.Reason reason) {
        ReservationLedger ledger = new ReservationLedger("DEMO-1", 1);
        return catchThrowableOfType(ReservationRejected.class, () -> {
            switch (reason) {
                case SKU_NOT_FOUND -> ledger.reserve("first", "OTHER-1", 1);
                case INSUFFICIENT_STOCK -> ledger.reserve("first", "DEMO-1", 2);
                case KEY_REUSED -> {
                    ledger.reserve("first", "DEMO-1", 1);
                    ledger.reserve("first", "DEMO-1", 2);
                }
            }
        });
    }

    private String reserve(String key, String body) throws Exception {
        String response = mvc.perform(post("/reservations")
                        .contentType(MediaType.APPLICATION_JSON)
                        .header("Idempotency-Key", key)
                        .content(body))
                .andReturn().getResponse().getContentAsString();
        return JsonPath.read(response, "$.code");
    }

    private static List<String> warnings(CapturedOutput output) {
        return output.getAll().lines().filter(line -> line.contains(" WARN ")).toList();
    }
}
